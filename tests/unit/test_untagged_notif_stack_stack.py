import aws_cdk as core
import aws_cdk.assertions as assertions

from untagged_notif_stack.untagged_notif_stack_stack import UntaggedNotifStackStack

# example tests. To run these tests, uncomment this file along with the example
# resource in untagged_notif_stack/untagged_notif_stack_stack.py
def test_sqs_queue_created():
    app = core.App()
    stack = UntaggedNotifStackStack(app, "untagged-notif-stack")
    template = assertions.Template.from_stack(stack)

#     template.has_resource_properties("AWS::SQS::Queue", {
#         "VisibilityTimeout": 300
#     })
