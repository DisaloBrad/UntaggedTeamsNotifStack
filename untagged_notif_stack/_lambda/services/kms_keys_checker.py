import boto3
import botocore.exceptions
from common.check_tags import check_tags
from common.utils import extract_email




    
def handle_kms_event(event, awsRegion, awsAccount, principalId):
    key_id = event['resourceDetails']['detail']['responseElements']['keyMetadata']['keyId']
    key_arn = event['resourceDetails']['detail']['responseElements']['keyMetadata']['arn']

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    
    kms = boto3.client('kms', region_name=awsRegion)
    try:
        response = kms.list_resource_tags(KeyId=key_id)
        tag_set = response.get('Tags', [])
        print('tag_set',tag_set)

    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'NotFoundException':
            print(f"KMS key {key_id} does not exist.")
            return "key does not exist"
        elif error_code == 'AccessDeniedException':
            print(f"Access denied for KMS key {key_id}.")
            return "access denied"
        else:
            raise

    check_tags(
        tag_set, 'KMS', key_id,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"
