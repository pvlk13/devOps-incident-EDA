init:
\tcd infra/environments/dev && terraform init

plan:
\tcd infra/environments/dev && terraform plan

apply:
\tcd infra/environments/dev && terraform apply

fmt:
\tterraform fmt -recursive

validate:
\tcd infra/environments/dev && terraform validate
