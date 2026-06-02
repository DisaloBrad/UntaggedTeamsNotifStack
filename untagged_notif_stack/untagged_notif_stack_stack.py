from aws_cdk import (
    Duration,
    Stack,
    Tags,
    aws_lambda as _lambda,
    aws_iam as iam,
    aws_events as events,
    aws_events_targets as targets,
    aws_stepfunctions as sfn,
    aws_stepfunctions_tasks as tasks
)
from constructs import Construct
import os

class UntaggedNotifStackStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id,                         
                        description="The stack is for notifying if there is a untagged resource in the account. ",
                        **kwargs)
        
        # Map of account IDs to webhook URLs
        account_webhook_map = {
                    }
        account_id = Stack.of(self).account
        print(f"Deploying to account: {account_id}")
        webhook_url = account_webhook_map.get(account_id)
        if webhook_url is None:
            raise ValueError(f"No webhook URL configured for account {account_id}")


        # Add a tag to the stack (this will apply to ALL resources in this stack)
        Tags.of(self).add("assignee", "652")
        Tags.of(self).add("use_case", "1355")
        Tags.of(self).add("application_name", "-")
        Tags.of(self).add("application_type", "-")
        Tags.of(self).add("iac_repository", "-")


        ######### LAMBDA #########
        # Lambda Role
        my_role = iam.Role(self, "UntaggedResourceNotificationForwarderLambdaRole",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com")
        )

        # Lambda Function
        lambda_function_tag = _lambda.Function(self, "UntaggedReporterLambda",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="lambda_code.lambda_handler",
            code=_lambda.Code.from_asset(os.path.join("untagged_notif_stack", "_lambda")),
            role=my_role,
            environment={
                "MSTeamsWebhookURL": webhook_url
            },
            timeout= Duration.seconds(300)
        )

        # Put the retry on failure to ZERO
        _lambda.EventInvokeConfig(self, "UntaggedReporterLambdaEventInvokeConfig",
            function=lambda_function_tag,
            max_event_age=Duration.hours(1),
            retry_attempts=0
        )


        # Cost Explorer permissions
        lambda_function_tag.add_to_role_policy(iam.PolicyStatement(
            actions=["ec2:DescribeInstances",
                "s3:GetBucketTagging",
                "s3:GetJobTagging",
                "s3:GetObjectVersionTagging",
                "s3:GetStorageLensConfigurationTagging",
                "s3:ListTagsForResource",
                "s3:GetObjectTagging",
                "ec2:*",
                "ecs:*",
                "athena:*",
                "elasticloadbalancing:*",
                "logs:ListTagsLogGroup",
                "logs:DescribeLogGroups",
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents",
                "quicksight:*",
                "sagemaker:*",
                "dynamodb:*",
                "glue:*",
                "rds:*",
                "apprunner:*",
                "aoss:*",
                "secretsmanager:*",
                "kms:ListResourceTags",
                "wafv2:*",
                "apigateway:*",
                "apigatewayv2:*",
                "cloudtrail:*"
            ], 

            resources=["*"]
        ))


        ######### STEPFUNCTION #########
        # Step 1: Wait 3 days
        wait = sfn.Wait(
            self, "Wait3Days",
            time=sfn.WaitTime.duration(Duration.days(3))
        )


        # Step 2: Call Lambda function
        invoke_lambda = tasks.LambdaInvoke(
            self, "Check Resource Tags",
            lambda_function=lambda_function_tag,
            payload=sfn.TaskInput.from_object({
                "resourceDetails": sfn.JsonPath.entire_payload
            }),
            output_path="$.Payload"
        )

        # Define state machine
        definition = wait.next(invoke_lambda)

        state_machine = sfn.StateMachine(
            self, "CheckTaggingStateMachine",
            definition=definition,
            timeout=Duration.days(4)  # to ensure it doesn't exceed timeout
        )

        # Grant Step Function permission to invoke Lambda
        lambda_function_tag.grant_invoke(state_machine.role)





        ######### EVENTBRIDGE #########
        self.create_event_rule(
            "S3CreateBucketRule",
            events.EventPattern(
                source=["aws.s3"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["s3.amazonaws.com"],
                    "eventName": ["CreateBucket"],
                    "requestParameters": {
                        "bucketName": [{
                            "anything-but": [
                                f"aws-athena-query-results-{account_id}-eu-west-1",
                                f"aws-athena-query-results-{account_id}-eu-central-1"
                            ]
                        }]
                    },
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "ApprunnerCreateServiceRule",
            events.EventPattern(
                source=["aws.apprunner"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["apprunner.amazonaws.com"],
                    "eventName": ["CreateService"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "DDBCreateTableRule",
            events.EventPattern(
                source=["aws.dynamodb"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["dynamodb.amazonaws.com"],
                    "eventName": ["CreateTable"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "sagemakerCreateNotebookInstanceRule",
            events.EventPattern(
                source=["aws.sagemaker"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["sagemaker.amazonaws.com"],
                    "eventName": ["CreateNotebookInstance"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "rdsCreateDBInstanceRule",
            events.EventPattern(
                source=["aws.rds"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["rds.amazonaws.com"],
                    "eventName": ["CreateDBInstance"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "ecsCreateClusterRule",
            events.EventPattern(
                source=["aws.ecs"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["ecs.amazonaws.com"],
                    "eventName": ["CreateCluster"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "glueCreateCrawlerRule",
            events.EventPattern(
                source=["aws.dynglueamodb"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["glue.amazonaws.com"],
                    "eventName": ["CreaCreateCrawlerteTable"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "glueCreateJobRule",
            events.EventPattern(
                source=["aws.glue"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["glue.amazonaws.com"],
                    "eventName": ["CreateJob"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "aossCreateCollectionRule",
            events.EventPattern(
                source=["aws.aoss"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["aoss.amazonaws.com"],
                    "eventName": ["CreateCollection"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "apigatewayCreateRestApiRule",
            events.EventPattern(
                source=["aws.apigateway"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["apigateway.amazonaws.com"],
                    "eventName": ["CreateRestApi"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "apigatewayv2CreateApiRule",
            events.EventPattern(
                source=["aws.apigatewayv2"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["apigatewayv2.amazonaws.com"],
                    "eventName": ["CreateApi"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "secretsmanagerCreateSecretRule",
            events.EventPattern(
                source=["aws.secretsmanager"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["secretsmanager.amazonaws.com"],
                    "eventName": ["CreateSecret"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "kmsCreateKeyRule",
            events.EventPattern(
                source=["aws.kms"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["kms.amazonaws.com"],
                    "eventName": ["CreateKey"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "wafv2CreateWebACLRule",
            events.EventPattern(
                source=["aws.wafv2"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["wafv2.amazonaws.com"],
                    "eventName": ["CreateWebACL"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "ec2RunInstancesRule",
            events.EventPattern(
                source=["aws.ec2"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["ec2.amazonaws.com"],
                    "eventName": ["RunInstances"],
                    "userAgent": {
                        "anything-but": ["autoscaling.amazonaws.com"]
                        },
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "elasticloadbalancingCreateLoadBalancerRule",
            events.EventPattern(
                source=["aws.elasticloadbalancing"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["elasticloadbalancing.amazonaws.com"],
                    "eventName": ["CreateLoadBalancer"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "athenaCreateWorkGroupRule",
            events.EventPattern(
                source=["aws.athena"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["athena.amazonaws.com"],
                    "eventName": ["CreateWorkGroup"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "ec2CreateVpcEndpointRule",
            events.EventPattern(
                source=["aws.ec2"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["ec2.amazonaws.com"],
                    "eventName": ["CreateVpcEndpoint"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )

        self.create_event_rule(
            "ec2CreateNatGatewayRule",
            events.EventPattern(
                source=["aws.ec2"],
                detail_type=["AWS API Call via CloudTrail"],
                detail={
                    "eventSource": ["ec2.amazonaws.com"],
                    "eventName": ["CreateNatGateway"],
                    "errorCode": [{
                        "exists": False
                        }]
                }
            ),
            state_machine
        )



    def create_event_rule(self, rule_id: str, event_pattern: events.EventPattern, state_machine: sfn.StateMachine):
        rule = events.Rule(
            self, rule_id,
            event_pattern=event_pattern
        )
        rule.add_target(
            targets.SfnStateMachine(
                state_machine,
                input=events.RuleTargetInput.from_event_path("$")
            ) # type: ignore
        )
        return rule