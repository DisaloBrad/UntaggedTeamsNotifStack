import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions





def handle_opensearch_collection_event(event, awsRegion, awsAccount, principalId):
    collection_name = event['resourceDetails']['detail']['requestParameters']['name']
    collection_arn = event['resourceDetails']['detail']['responseElements']['createCollectionDetail']['arn']

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    
    opensearch = boto3.client('opensearchserverless')
    try:
        response = opensearch.list_tags_for_resource(resourceArn=collection_arn)
        tag_set = response.get('tags', [])
        print('tag_set',tag_set)

    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'ResourceNotFoundException':
            print(f"OpenSearch Serverless collection {collection_name} not found.")
            return "collection not found"
        elif error_code == 'AccessDeniedException':
            print(f"Access denied for OpenSearch Serverless collection {collection_name}.")
            return "access denied"
        else:
            raise

    check_tags(
        tag_set, 'OpenSearch Serverless Collection', collection_name,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"