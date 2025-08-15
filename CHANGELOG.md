# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).


## [0.3.3-alpha] - 2019-02-23
### Changed
- Added base pages for login and home page
    - no restrictions yet for any user
    - only base templates used via [Minty](https://bootswatch.com/minty/)
- Unregistered non-critical admin fields.
- MAJOR - Added Cooperative Assignee and Farmer models
- MAJOR - Registed Cooperative Assignee to be added via Cooperative


## [0.3.1-alpha] - 2019-02-19
### Changed
- Working deployed setup on Heroku
    - database deployed
    - admin access working
    - initial administrators created
- Static files are still hosted from S3

### Added
- Python libraries
    - [Django Heroku](https://github.com/heroku/django-heroku)
    - [Psycopg2](http://initd.org/psycopg/docs/), for Postgres connection
    - [Decouple](https://github.com/henriquebastos/python-decouple), 12-factor based library for config saving
    - [Django Database URL](https://github.com/henriquebastos/python-decouple), 12-factor based helper for database config.


## [0.2.1] - 2019-02-15
### Changed
- Working models
    - Cooperative
    - Pickup Location
    - Coop Bank Account
- Working Administration Portal with Logos

### Added
- Libraries
    - CrispyForms
    - HashId Field
    - Phone Field
    - AWS CLI - for deployment
- Deployment to Amazon
    - ebextensions base file
    - PostgreSQL deployment

## [0.1.0-alpha] - 2019-02-04
### Added
- Base files
    - Pipfile and Pipfile.lock
    - .gitignore
    - CHANGELOG.md and README.md
- Base models
    - CustomUser
    - BankAccount
    - Location
- Base mixins
    - TimeStamp
    - UserType
    - Address

