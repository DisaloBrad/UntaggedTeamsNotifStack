import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions





def handle_dynamodb_event(event, awsRegion, awsAccount, principalId):
    tableName = event['resourceDetails']['detail']['responseElements']['tableDescription']['tableName']
    tableArn = event['resourceDetails']['detail']['responseElements']['tableDescription']['tableArn']

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    
    ddb = boto3.client('dynamodb', region_name=awsRegion)
    try:
        ddb.describe_table(TableName=tableName)

        ddb_response = ddb.list_tags_of_resource(ResourceArn=tableArn)
        tag_set = ddb_response.get('Tags', [])
        print('tag_set',tag_set)

    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'ResourceNotFoundException':
            print(f"DynamoDB table {tableName} does not exist.")
            return "table does not exist"
        elif error_code == 'AccessDeniedException':
            print(f"Access denied for DynamoDB table {tableName}.")
            return "access denied"
        else:
            raise
            
    check_tags(
        tag_set, 'DynamoDB', tableName,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"
