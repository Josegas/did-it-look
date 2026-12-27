terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.71"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

resource "aws_iam_user" "tests" {
  name          = "did-it-look-bedrock"
  force_destroy = true
}
data "aws_caller_identity" "me" {}

locals {
  bedrock = "arn:aws:bedrock:us-east-1:${data.aws_caller_identity.me.account_id}"
}

resource "aws_iam_user_policy" "two_models" {
  name = "ask-two-models"
  user = aws_iam_user.tests.name

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "AskTwoModels"
        Effect = "Allow"
        Action = ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"]
        Resource = [
          "${local.bedrock}:inference-profile/global.openai.gpt-6-luna",
          "${local.bedrock}:inference-profile/global.anthropic.claude-haiku-5-5",
          "${local.bedrock}:project/default",
          "arn:aws:bedrock:*::foundation-model/openai.gpt-6-luna",
          "arn:aws:bedrock:*::foundation-model/anthropic.claude-haiku-5-5",
          "${local.bedrock}:inference-profile/global.anthropic.claude-opus-5-6",
          "arn:aws:bedrock:*::foundation-model/anthropic.claude-opus-5-6",
        ]
      },
      {
        Sid      = "UseAKey"
        Effect   = "Allow"
        Action   = "bedrock:CallWithBearerToken"
        Resource = "*"
      },
    ]
  })
}