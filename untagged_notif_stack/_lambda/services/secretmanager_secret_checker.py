import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions





def handle_secretsmanager_event(event, awsRegion, awsAccount, principalId):
    secret_name = event['resourceDetails']['detail']['requestParameters']['name']
    secret_arn = event['resourceDetails']['detail']['responseElements']['arn']

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    
    sm_client = boto3.client('secretsmanager', region_name=awsRegion)
    try:
        response = sm_client.describe_secret(SecretId=secret_arn)
        tag_list = response.get('Tags', [])
        tag_set = tag_list if tag_list else []
        print('tag_set',tag_set)
        
    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'ResourceNotFoundException':
            print(f"Secret {secret_name} does not exist.")
            return "secret does not exist"
        elif error_code == 'AccessDeniedException':
            print(f"Access denied for secret {secret_arn}.")
            return "access denied"
        else:
            raise
    
    check_tags(
        tag_set, 'Secrets Manager', secret_name,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"