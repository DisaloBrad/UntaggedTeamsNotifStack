import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions





def handle_ecs_event(event, awsRegion, awsAccount, principalId):
    clusterName = event['resourceDetails']['detail']['responseElements']['cluster']['clusterName']
    clusterArn = event['resourceDetails']['detail']['responseElements']['cluster']['clusterArn']

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    
    ecs = boto3.client('ecs')
    try:
        response = ecs.describe_clusters(clusters=[clusterArn])
        response = ecs.list_tags_for_resource(resourceArn=clusterArn)
        tag_set = response.get('tags', [])
        print('tag_set',tag_set)
    
    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'ClusterNotFoundException':
                print(f"Cluster {clusterName} does not exist.")
                return "cluster does not exist"
        elif error_code == 'AccessDeniedException':
            print(f"Access denied for ECS cluster {clusterArn}.")
            return "access denied"
        
    check_tags(
        tag_set, 'ECS Cluster', clusterName,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"
