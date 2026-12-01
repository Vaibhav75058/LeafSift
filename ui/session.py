import hashlib
import tempfile

from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone

import streamlit as st

from core.document_handler import (
    validate_file,
    SUPPORTED_TYPES
)

from utils.security import (
    RequestLimiter,
    validate_filename
)


MAX_DOCUMENTS = 5
MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_COMBINED_SIZE = 20 * 1024 * 1024
MAX_EXPORT_SIZE = 50 * 1024 * 1024
MAX_OPERATION_HISTORY = 500


def initialize_session():

    defaults = {
        "workspace_id": uuid4().hex,
        "page": "Dashboard",
        "documents": [],
        "results": {},
        "operations": [],
        "downloads": [],
        "chat_engine": None,
        "chat_document_ids": [],
        "uploader_version": 0,
        "result_versions": {},
        "result_sources": {},
        "failed_operations": 0,
        "successful_operations": 0,
        "total_tokens_used": 0,
        "total_response_time": 0.0,
        "api_consent": False,
        "request_limiter": RequestLimiter()
    }

    for key, value in defaults.items():

        if key not in st.session_state:

            st.session_state[key] = value


def navigate(page):

    st.session_state.page = page


def check_ai_access():

    if not st.session_state.api_consent:

        raise PermissionError(
            "Document processing consent is required."
        )

    st.session_state.request_limiter.check()


def save_documents(uploaded_files):

    if not uploaded_files:

        raise ValueError(
            "Select at least one document."
        )

    existing = st.session_state.documents

    hashes = {
        document["sha256"]
        for document in existing
    }

    total_size = sum(
        document["size"]
        for document in existing
    )

    pending = []

    for uploaded_file in uploaded_files:

        filename = validate_filename(
            uploaded_file.name
        )

        extension = Path(filename).suffix.lower()

        if extension not in SUPPORTED_TYPES:

            raise ValueError(
                "Unsupported file format."
            )

        content = uploaded_file.getvalue()

        if not content:

            raise ValueError(
                f"{filename} is empty."
            )

        if len(content) > MAX_FILE_SIZE:

            raise ValueError(
                f"{filename} exceeds 10 MB."
            )

        digest = hashlib.sha256(content).hexdigest()

        if digest in hashes:

            continue

        if len(existing) + len(pending) >= MAX_DOCUMENTS:

            raise ValueError(
                "Maximum 5 documents allowed."
            )

        total_size += len(content)

        if total_size > MAX_COMBINED_SIZE:

            raise ValueError(
                "Combined size exceeds 20 MB."
            )

        with tempfile.TemporaryDirectory() as folder:

            path = Path(folder) / filename

            path.write_bytes(content)

            validate_file(path)

        pending.append({
            "id": uuid4().hex,
            "filename": filename,
            "extension": extension,
            "content": content,
            "size": len(content),
            "sha256": digest
        })

        hashes.add(digest)

    if pending:

        st.session_state.documents.extend(pending)

        invalidate_results()

    return len(pending)


def get_document(document_id):

    for document in st.session_state.documents:

        if document["id"] == document_id:

            return document

    raise ValueError("Document not found.")


def get_document_ids():

    return [
        document["id"]
        for document in st.session_state.documents
    ]


def document_label(document_id):

    document = get_document(document_id)

    return (
        f"{document['filename']} "
        f"({document_id[:6]})"
    )


def invalidate_results():

    st.session_state.results = {}

    st.session_state.result_versions = {}

    st.session_state.result_sources = {}

    st.session_state.downloads = []

    st.session_state.chat_engine = None

    st.session_state.chat_document_ids = []


def clear_result(key):

    st.session_state.results.pop(key, None)

    st.session_state.result_versions.pop(key, None)

    st.session_state.result_sources.pop(key, None)


def remove_document(document_id):

    st.session_state.documents = [
        document
        for document in st.session_state.documents
        if document["id"] != document_id
    ]

    invalidate_results()

    st.session_state.uploader_version += 1


def clear_workspace():

    st.session_state.documents = []

    st.session_state.operations = []

    st.session_state.failed_operations = 0

    st.session_state.successful_operations = 0

    st.session_state.total_tokens_used = 0

    st.session_state.total_response_time = 0.0

    invalidate_results()

    st.session_state.workspace_id = uuid4().hex

    st.session_state.uploader_version += 1


def materialize_documents(document_ids, folder):

    if not document_ids:

        raise ValueError("No documents selected.")

    if len(document_ids) != len(set(document_ids)):

        raise ValueError("Duplicate document selection.")

    paths = []

    for document_id in document_ids:

        document = get_document(document_id)

        directory = Path(folder) / document_id

        directory.mkdir(
            parents=True,
            exist_ok=True
        )

        filename = validate_filename(
            document["filename"]
        )

        path = directory / filename

        path.write_bytes(document["content"])

        paths.append(str(path))

    return paths


def record_operation(feature, result):

    tokens = result.get("total_tokens") or 0

    response_time = result.get("response_time") or 0

    st.session_state.successful_operations += 1

    st.session_state.total_tokens_used += tokens

    st.session_state.total_response_time += response_time

    st.session_state.operations.append({

        "Feature": feature,

        "Status": "Success",

        "Model": result.get("model"),

        "Response Time": response_time,

        "Input Tokens": (
            result.get("input_tokens") or 0
        ),

        "Output Tokens": (
            result.get("output_tokens") or 0
        ),

        "Total Tokens": tokens,

        "Timestamp": datetime.now(
            timezone.utc
        ).isoformat()
    })

    if len(st.session_state.operations) > MAX_OPERATION_HISTORY:

        st.session_state.operations.pop(0)


def record_failure(feature):

    st.session_state.failed_operations += 1


def store_result(
    key,
    result,
    feature,
    document_ids=None
):

    st.session_state.results[key] = result

    st.session_state.result_versions[key] = uuid4().hex

    st.session_state.result_sources[key] = [
        get_document(document_id)["filename"]

        for document_id in (document_ids or [])
    ]

    record_operation(feature, result)


def get_result(key):

    return st.session_state.results.get(key)


def get_result_version(key):

    return st.session_state.result_versions.get(key)


def store_download(download, origin):

    item = {

        "id": uuid4().hex,

        "origin": origin,

        "filename": download["filename"],

        "mime_type": download["mime_type"],

        "data": download["data"],

        "size_bytes": download["size_bytes"]
    }

    if item["size_bytes"] > MAX_EXPORT_SIZE:

        raise ValueError("Export is too large.")

    downloads = st.session_state.downloads

    downloads.append(item)

    while (
        len(downloads) > 20
        or sum(
            file["size_bytes"]
            for file in downloads
        ) > MAX_EXPORT_SIZE
    ):

        downloads.pop(0)

    return item


def get_statistics():

    successful = st.session_state.successful_operations

    failed = st.session_state.failed_operations

    total_time = st.session_state.total_response_time

    return {

        "documents": len(
            st.session_state.documents
        ),

        "operations": successful,

        "failed_operations": failed,

        "total_requests": successful + failed,

        "total_tokens": (
            st.session_state.total_tokens_used
        ),

        "exports": len(
            st.session_state.downloads
        ),

        "average_response_time": round(
            total_time / successful, 2
        ) if successful else 0,

        "success_rate": round(
            successful / (successful + failed) * 100,
            2
        ) if successful + failed else 0
    }