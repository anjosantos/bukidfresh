# BukidFresh MVP

## Description

This is BukidFresh main module for managing all key details in our platform. On top of this we'll build an API to connect to other apps (i.e., Mobile, Web Frontend, etc.)

Backend and Frontend is written in the same codebase. Backend is in Django Python and Frontend is in ReactJS. We deploy it through Docker with nginx.

## Features

* Add cooperatives and their designated assignees
* Add registered farmers
* Add warehouses as points of delivery


#prod commands
docker-compose -f docker-compose.prod.yml down
docker-compose -f docker-compose.prod.yml up -d --build
docker-compose -f docker-compose.prod.yml exec backend python manage.py migrate --noinput
docker-compose -f docker-compose.prod.yml exec backend python manage.py compilescss
docker-compose -f docker-compose.prod.yml exec backend python manage.py collectstatic --no-input --clear
docker-compose -f docker-compose.prod.yml exec backend python manage.py shell_plus

docker-compose down
docker-compose up -d --build

docker-compose -f docker-compose.prod.yml exec db psql --username=<db-user> --dbname=<db-name>