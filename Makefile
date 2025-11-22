.PHONY: help install test lint format clean deploy destroy diff

help:
	@echo "Black Aura - AWS CDK Infrastructure"
	@echo ""
	@echo "Available commands:"
	@echo "  make install       - Install all dependencies"
	@echo "  make test          - Run unit tests"
	@echo "  make lint          - Run linters (flake8)"
	@echo "  make format        - Format code with black"
	@echo "  make check         - Run tests, lint, and format check"
	@echo "  make clean         - Clean build artifacts"
	@echo "  make synth         - Synthesize CDK to CloudFormation"
	@echo "  make diff          - Show CloudFormation changes"
	@echo "  make deploy-dev    - Deploy to development"
	@echo "  make deploy-prod   - Deploy to production"
	@echo "  make deploy        - Deploy all stacks"
	@echo "  make destroy-dev   - Destroy development stacks"
	@echo "  make destroy       - Destroy all stacks"

install:
	npm install
	pip install -r requirements.txt
	@echo "✓ Dependencies installed"

test:
	pytest tests/ -v --tb=short

lint:
	flake8 src/ lambda_layers/ tests/ --max-line-length=100

format:
	black src/ lambda_layers/ tests/

check: test lint
	black --check src/ lambda_layers/ tests/
	@echo "✓ All checks passed"

clean:
	rm -rf cdk.out/
	rm -rf dist/
	rm -rf build/
	rm -rf *.egg-info
	find . -type d -name __pycache__ -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
	@echo "✓ Clean complete"

synth:
	cdk synth
	@echo "✓ CDK synthesized"

diff:
	cdk diff

deploy-dev:
	cdk deploy --all --require-approval=never -c environment=dev

deploy-prod:
	cdk deploy --all --require-approval=never -c environment=prod

deploy:
	cdk deploy --all --require-approval=never

destroy-dev:
	cdk destroy --all --force -c environment=dev

destroy:
	cdk destroy --all --force

logs-health:
	aws logs tail /aws/lambda/black-aura-dev-health-check --follow

logs-users:
	aws logs tail /aws/lambda/black-aura-dev-create-user --follow

logs-notifications:
	aws logs tail /aws/lambda/black-aura-dev-notification-processor --follow

test-health:
	aws lambda invoke \
		--function-name black-aura-dev-health-check \
		--payload '{}' \
		response.json
	cat response.json

bootstrap:
	cdk bootstrap

debug:
	cdk deploy --all --require-approval=never --verbose

version:
	@cdk --version
	@npm --version
	@python --version
