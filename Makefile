# Makefile para facilitar comandos comunes del proyecto

.PHONY: help build up down restart logs clean test migrate migration shell db-shell

help: ## Mostrar esta ayuda
	@echo "Comandos disponibles:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

build: ## Construir los contenedores
	docker-compose build

up: ## Iniciar los servicios
	docker-compose up -d

down: ## Detener los servicios
	docker-compose down

restart: ## Reiniciar los servicios
	docker-compose restart

logs: ## Ver logs de los servicios
	docker-compose logs -f

clean: ## Limpiar contenedores, volúmenes e imágenes
	docker-compose down -v
	docker system prune -f

test: ## Ejecutar tests
	docker-compose exec api pytest

migrate: ## Aplicar migraciones de base de datos
	docker-compose exec api alembic upgrade head

migration: ## Crear una nueva migración (usar: make migration msg="descripción")
	docker-compose exec api alembic revision --autogenerate -m "$(msg)"

shell: ## Acceder al shell del contenedor de la API
	docker-compose exec api bash

db-shell: ## Acceder al shell de PostgreSQL
	docker-compose exec postgres psql -U postgres -d vuala_db

install: ## Instalación completa (build + up + migrate)
	make build
	make up
	sleep 5
	make migrate

dev: ## Modo desarrollo (build + up con logs)
	make build
	docker-compose up
