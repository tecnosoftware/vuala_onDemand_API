#!/bin/bash

# Script para probar los endpoints de la API

API_URL="http://localhost:8000"

echo "🧪 Probando API de VUALA"
echo "======================="

# Health Check
echo -e "\n1️⃣ Health Check"
curl -X GET "$API_URL/health" | jq

echo -e "\n2️⃣ Database Health Check"
curl -X GET "$API_URL/health/db" | jq

# Crear usuario
echo -e "\n3️⃣ Crear usuario"
USER_RESPONSE=$(curl -s -X POST "$API_URL/api/v1/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "full_name": "Test User",
    "password": "testpassword123"
  }')

echo $USER_RESPONSE | jq

USER_ID=$(echo $USER_RESPONSE | jq -r '.id')

# Obtener usuario
echo -e "\n4️⃣ Obtener usuario (ID: $USER_ID)"
curl -s -X GET "$API_URL/api/v1/users/$USER_ID" | jq

# Listar usuarios
echo -e "\n5️⃣ Listar todos los usuarios"
curl -s -X GET "$API_URL/api/v1/users/" | jq

# Actualizar usuario
echo -e "\n6️⃣ Actualizar usuario"
curl -s -X PUT "$API_URL/api/v1/users/$USER_ID" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Test User Updated"
  }' | jq

# Eliminar usuario
echo -e "\n7️⃣ Eliminar usuario"
curl -s -X DELETE "$API_URL/api/v1/users/$USER_ID" | jq

echo -e "\n✅ Pruebas completadas"
