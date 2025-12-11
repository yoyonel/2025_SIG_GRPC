#!/bin/bash -ex

SRC_DIR=./src/tutorial_2025_sig_grpc
PROTO_DIR=${PROTO_DIR:-"${SRC_DIR}"/proto}
API_OUT=${API_OUT:-"${SRC_DIR}"/api/stub}

# remove and rebuild API
rm -rf "${API_OUT}"
mkdir -p "${API_OUT}"

# Generate API from protofile hook.proto
python -m grpc_tools.protoc \
        --experimental_allow_proto3_optional \
        --proto_path="${PROTO_DIR}" \
        --python_out="${API_OUT}" \
        --pyi_out="${API_OUT}" \
        --grpc_python_out="${API_OUT}" \
        "${PROTO_DIR}"/search.proto

# fix python import for generated code
sed -i \
    's/import search_pb2 as search__pb2/import tutorial_2025_sig_grpc.api.stub.search_pb2 as search__pb2/g' \
    "${API_OUT}"/search_pb2_grpc.py

# add __init__.py
touch "${API_OUT}"/__init__.py

