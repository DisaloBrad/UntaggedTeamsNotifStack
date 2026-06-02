import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions





def handle_sagemaker_event(event, awsRegion, awsAccount, principalId):
    notebookInstanceName = event['resourceDetails']['detail']['requestParameters']['notebookInstanceName']
    notebookInstanceArn = event['resourceDetails']['detail']['responseElements']['notebookInstanceArn']

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    
    sagemaker = boto3.client('sagemaker')
    try:
        response = sagemaker.list_tags(ResourceArn=notebookInstanceArn)
        tag_set = response.get('Tags', [])
        print('tag_set',tag_set)

    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'ValidationException':
            print(f"Sagemaker Notebook {notebookInstanceName} does not exist.")
            return "sagemaker instance does not exist"
        elif error_code == 'AccessDeniedException':
            print(f"Access denied for sagemaker instance {notebookInstanceName}.")
            return "access denied"
        else:
            raise
        
    check_tags(
        tag_set, 'SageMaker Notebook', notebookInstanceName,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"
