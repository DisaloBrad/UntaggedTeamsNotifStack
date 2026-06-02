import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions





def handle_rds_event(event, awsRegion, awsAccount, principalId):
    db_instance_id = event['resourceDetails']['detail']['requestParameters']['dBInstanceIdentifier']
    db_instance_arn = event['resourceDetails']['detail']['responseElements']['dBInstanceArn']
    engine = event['resourceDetails']['detail']['responseElements']['engine']

    service_name = "DocumentDB" if engine == "docdb" else "RDS"

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    
    rds = boto3.client('rds', region_name=awsRegion)
    try:
        rds.describe_db_instances(DBInstanceIdentifier=db_instance_id)

        response = rds.list_tags_for_resource(ResourceName=db_instance_arn)
        tag_set = response.get('TagList', [])
        print('tag_set',tag_set)
        
    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'DBInstanceNotFound':
            print(f"RDS instance {db_instance_id} does not exist.")
            return "instance does not exist"
        elif error_code == 'AccessDeniedException':
            print(f"Access denied for RDS instance {db_instance_id}.")
            return "access denied"
        else:
            raise
        
    check_tags(
        tag_set, service_name, db_instance_id,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"