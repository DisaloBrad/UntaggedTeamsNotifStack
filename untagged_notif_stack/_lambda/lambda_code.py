import json
import boto3
import os
from services import *


MSTeamsWebhookURL = os.environ.get('MSTeamsWebhookURL')


def lambda_handler(event, context):
    print('event:',event)
    eventSource = event['resourceDetails']['detail']['eventSource']
    eventName = event['resourceDetails']['detail']['eventName']
    awsRegion = event['resourceDetails']['detail']['awsRegion']
    awsAccount = event['resourceDetails']['detail']['recipientAccountId']
    principalId = event['resourceDetails']['detail']['userIdentity']['principalId']
    
    sns = boto3.client('sns')

    if eventSource == "s3.amazonaws.com" and eventName == "CreateBucket":
        handle_s3_event(event, awsRegion, awsAccount, principalId)

    elif eventSource == "ec2.amazonaws.com" and eventName == "RunInstances":
        handle_ec2_event(event, awsRegion, awsAccount, principalId)

    elif eventSource == "apprunner.amazonaws.com" and eventName == "CreateService":
        handle_apprunner_event(event, awsRegion, awsAccount, principalId)

    elif eventSource == "dynamodb.amazonaws.com" and eventName == "CreateTable":
        handle_dynamodb_event(event, awsRegion, awsAccount, principalId)

    elif eventSource == "sagemaker.amazonaws.com" and eventName == "CreateNotebookInstance":
        handle_sagemaker_event(event, awsRegion, awsAccount, principalId)

    elif eventSource == "rds.amazonaws.com" and eventName == "CreateDBInstance":
        handle_rds_event(event, awsRegion, awsAccount, principalId)

    elif eventSource == "ecs.amazonaws.com" and eventName == "CreateCluster":
        handle_ecs_event(event, awsRegion, awsAccount, principalId)

    elif eventSource == "glue.amazonaws.com" and eventName == "CreateCrawler":
        handle_glue_crawler_event(event, awsRegion, awsAccount, principalId)

    elif eventSource == "glue.amazonaws.com" and eventName == "CreateJob":
        handle_glue_job_event(event, awsRegion, awsAccount, principalId)

    elif eventSource == "aoss.amazonaws.com" and eventName == "CreateCollection":
        handle_opensearch_collection_event(event, awsRegion, awsAccount, principalId)
    
    elif eventSource == "ec2.amazonaws.com" and eventName == "CreateVpcEndpoint":
        handle_vpc_endpoint_event(event, awsRegion, awsAccount, principalId)

    elif eventSource == "ec2.amazonaws.com" and eventName == "CreateNatGateway":
        handle_nat_gateway_event(event, awsRegion, awsAccount, principalId)
    
    elif eventSource == "wafv2.amazonaws.com" and eventName == "CreateWebACL":
        handle_waf_event(event, awsRegion, awsAccount, principalId)

    elif (eventSource == "apigateway.amazonaws.com" and eventName == "CreateRestApi") or (eventSource == "apigatewayv2.amazonaws.com" and eventName == "CreateApi"):
        handle_apigateway_event(event, awsRegion, awsAccount, principalId)

    elif eventSource == "secretsmanager.amazonaws.com" and eventName == "CreateSecret":
        handle_secretsmanager_event(event, awsRegion, awsAccount, principalId)

    elif eventSource == "kms.amazonaws.com" and eventName == "CreateKey":
        handle_kms_event(event, awsRegion, awsAccount, principalId)

    elif eventSource == "elasticloadbalancing.amazonaws.com" and eventName == "CreateLoadBalancer":
        handle_elb_event(event, awsRegion, awsAccount, principalId)

    elif eventSource == "athena.amazonaws.com" and eventName == "CreateWorkGroup":
        handle_athena_workgroup_event(event, awsRegion, awsAccount, principalId)


    # elif eventSource == "logs.amazonaws.com" and eventName == "CreateLogGroup":
    #     handle_cloudwatch_loggroup_event(event, awsRegion, awsAccount, principalId)

    # elif eventSource == "glue.amazonaws.com" and eventName == "CreateSession":
    #     handle_glue_session_event(event, awsRegion, awsAccount, principalId)

    # elif eventSource == "ec2.amazonaws.com" and eventName == "CreateNetworkInterface":
    #     handle_network_interface_event(event, awsRegion, awsAccount, principalId)



    else:
        print("It is not a known source")

    return {
        'statusCode': 200,
        'body': json.dumps("Processed")
    }
