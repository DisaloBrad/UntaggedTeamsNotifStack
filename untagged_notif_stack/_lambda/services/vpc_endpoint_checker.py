import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions





def handle_vpc_endpoint_event(event, awsRegion, awsAccount, principalId):
    vpce_id = event['resourceDetails']['detail']['responseElements']['CreateVpcEndpointResponse']['vpcEndpoint']['vpcEndpointId']

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    
    ec2 = boto3.client('ec2', region_name=awsRegion)
    try:
        response = ec2.describe_vpc_endpoints(VpcEndpointIds=[vpce_id])
        endpoints = response.get('VpcEndpoints', [])

        if not endpoints:
            print(f"VPC Endpoint {vpce_id} not found.")
            return "endpoint does not exist"
        
        tag_set = endpoints[0].get('Tags', [])
        print('tag_set',tag_set)

    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'InvalidVpcEndpointId.NotFound':
            print(f"VPC Endpoint {vpce_id} does not exist.")
            return "endpoint does not exist"
        elif error_code == 'UnauthorizedOperation':
            print(f"Access denied to VPC Endpoint {vpce_id}.")
            return "access denied"
        else:
            raise

    check_tags(
        tag_set, 'VPC Endpoint', vpce_id,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"