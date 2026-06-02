import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions





def handle_elb_event(event, awsRegion, awsAccount, principalId):
    event_name = event['resourceDetails']['detail']['eventName']

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"

    if event_name == "CreateLoadBalancer":
        if event['resourceDetails']['detail']['eventSource'] == "elasticloadbalancing.amazonaws.com":
            # elbv2 (ALB/NLB)
            lb_arn = event['resourceDetails']['detail']['responseElements']['loadBalancers'][0]['loadBalancerArn']
            lb_name = lb_arn.split('/')[-2]  # Extract load balancer name from ARN
            elbv2 = boto3.client('elbv2', region_name=awsRegion)
            try:
                response = elbv2.describe_tags(ResourceArns=[lb_arn])
                tag_set = response['TagDescriptions'][0].get('Tags', [])
                print('tag_set',tag_set)
                
            except botocore.exceptions.ClientError as e:
                error_code = e.response['Error']['Code']
                if error_code == 'LoadBalancerNotFound':
                    print(f"Loadbalancer {lb_name} does not exist.")
                    return "Loadbalancer does not exist"
                elif error_code == 'AccessDeniedException':
                    print(f"Access denied for Loadbalancer {lb_name}.")
                    return "access denied"
                else:
                    raise

            check_tags(
                tag_set, 'Application/Network Load Balancer', lb_name,
                awsRegion, awsAccount, UserEmail
            )
            return "handled"
            

        elif event['resourceDetails']['detail']['eventSource'] == "elasticloadbalancing.amazonaws.com" and 'loadBalancerName' in event['resourceDetails']['detail']['responseElements']:
            # elb (Classic)
            clb_name = event['resourceDetails']['detail']['responseElements']['loadBalancerName']
            clb_arn = f"arn:aws:elasticloadbalancing:{awsRegion}:{awsAccount}:loadbalancer/{clb_name}"
            elb = boto3.client('elb', region_name=awsRegion)
            try:
                response = elb.describe_tags(LoadBalancerNames=[clb_name])
                tag_set = response['TagDescriptions'][0].get('Tags', [])
                print('tag_set',tag_set)
                
            except botocore.exceptions.ClientError as e:
                error_code = e.response['Error']['Code']
                if error_code == 'LoadBalancerNotFound':
                    print(f"Loadbalancer {clb_name} does not exist.")
                    return "Loadbalancer does not exist"
                elif error_code == 'AccessDeniedException':
                    print(f"Access denied for Loadbalancer {clb_name}.")
                    return "access denied"
                else:
                    raise
                
            check_tags(
                tag_set, 'Classic Load Balancer', clb_name,
                awsRegion, awsAccount, UserEmail
            )
            return "handled"
            

    return "unsupported load balancer event"
