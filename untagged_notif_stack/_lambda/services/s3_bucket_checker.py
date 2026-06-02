import boto3
from common.check_tags import check_tags
from common.utils import *
import botocore.exceptions




 
def handle_s3_event(event, awsRegion, awsAccount, principalId):
    bucketName = event['resourceDetails']['detail']['requestParameters']['bucketName']
    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"

    s3 = boto3.client('s3')
    
    try:
        s3_response = s3.get_bucket_tagging(Bucket=bucketName)
        tag_set = s3_response.get('TagSet', [])
        print('tag_set',tag_set)
        
    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'NoSuchBucket':
            print(f"Bucket {bucketName} no longer exists.")
            return "bucket does not exist"
        elif error_code == 'NoSuchTagSet':
            tag_set = []  # No tags at all
        else:
            raise

    check_tags(
        tag_set, 'S3', bucketName,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"
