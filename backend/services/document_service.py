import hashlib
import json
import os


REGISTRY_PATH = (
    "vectorstore/document_registry.json"
)


def generate_file_hash(
    file_path: str
):

    sha256_hash = hashlib.sha256()  # Create a new SHA-256 hash object

    with open(
        file_path,
        "rb"
    ) as file:

        while True:

            file_chunk = file.read(
                8192
            )

            if not file_chunk:
                break

            sha256_hash.update( # Update the hash with the current chunk of the file
                file_chunk
            )

    return sha256_hash.hexdigest()


def load_document_registry():

    if not os.path.exists(
        REGISTRY_PATH
    ):
        return []

    with open(
        REGISTRY_PATH,
        "r",
        encoding="utf-8"
    ) as registry_file:

        return json.load(
            registry_file
        )


def is_duplicate_document( # Check if a document with the same hash already exists in the registry
    file_hash: str
):

    documents = (
        load_document_registry()
    )

    for document in documents:

        if (
            document["file_hash"]
            == file_hash
        ):
            return document

    return None


def register_document(
    filename: str,
    file_hash: str
):

    documents = (
        load_document_registry()
    )

    documents.append(
        {
            "filename": filename,
            "file_hash": file_hash
        }
    )

    os.makedirs(
        os.path.dirname(
            REGISTRY_PATH
        ),
        exist_ok=True
    )

    with open(
        REGISTRY_PATH,
        "w",
        encoding="utf-8"
    ) as registry_file:

        json.dump(
            documents,
            registry_file,
            ensure_ascii=False,
            indent=4
        )
        
def get_processed_documents():

    documents = load_document_registry()

    return [
        document["filename"]
        for document in documents
    ]


def get_document_chunks(
    filename: str
):

    metadata_path = (
        "vectorstore/metadata.json"
    )

    if not os.path.exists(
        metadata_path
    ):
        return []

    with open(
        metadata_path,
        "r",
        encoding="utf-8"
    ) as metadata_file:

        all_chunks = json.load(
            metadata_file
        )

    document_chunks = []

    for chunk in all_chunks:

        if (
            chunk["source"]
            == filename
        ):

            document_chunks.append(
                chunk
            )

    document_chunks.sort(
        key=lambda chunk: (
            chunk["page"],
            chunk.get(
                "chunk",
                0
            )
        )
    )

    return document_chunks


def remove_document_from_registry(
    filename: str
):

    documents = load_document_registry()

    documents = [
        document
        for document in documents
        if document["filename"] != filename
    ]

    with open(
        REGISTRY_PATH,
        "w",
        encoding="utf-8"
    ) as registry_file:

        json.dump(
            documents,
            registry_file,
            ensure_ascii=False,
            indent=4
        )