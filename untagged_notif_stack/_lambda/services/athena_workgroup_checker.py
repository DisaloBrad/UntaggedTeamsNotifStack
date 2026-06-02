import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions





def handle_athena_workgroup_event(event, awsRegion, awsAccount, principalId):
    workgroup_name = event['resourceDetails']['detail']['requestParameters']['name']
    workgroup_arn = f'arn:aws:athena:{awsRegion}:{awsAccount}:workgroup/{workgroup_name}'

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"

    athena = boto3.client('athena', region_name=awsRegion)
    try:
        athena.get_work_group(WorkGroup=workgroup_name)

        response = athena.list_tags_for_resource(ResourceARN=workgroup_arn)
        tag_set = response.get('Tags', [])
        print('tag_set',tag_set)

    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'InvalidRequestException':
            print(f"Athena workgroup {workgroup_name} does not exist.")
            return "workgroup does not exist"
        elif error_code == 'AccessDeniedException':
            print(f"Access denied for Athena workgroup {workgroup_name}.")
            return "access denied"
        else:
            raise
    
    check_tags(
        tag_set, 'Athena', workgroup_name,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"
