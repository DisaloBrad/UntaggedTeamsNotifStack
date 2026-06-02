import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions

def handle_apprunner_event(event, awsRegion, awsAccount, principalId):
    serviceName = event['resourceDetails']['detail']['requestParameters']['serviceName']
    serviceArn = event['resourceDetails']['detail']['responseElements']['service']['serviceArn']

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"

    apprunner = boto3.client('apprunner', region_name=awsRegion)

    try:
        # Check if the service exists (optional if list_tags_for_resource fails anyway)
        apprunner.describe_service(ServiceArn=serviceArn)

        response = apprunner.list_tags_for_resource(ResourceArn=serviceArn)
        tag_set = response.get('Tags', [])
        print('tag_set',tag_set)

    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'ResourceNotFoundException':
            print(f"App Runner service {serviceName} does not exist.")
            return "service does not exist"
        elif error_code == 'AccessDeniedException':
            print(f"Access denied for App Runner service {serviceName}.")
            return "access denied"
        else:
            raise

    check_tags(
        tag_set, 'AppRunner', serviceName,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"
