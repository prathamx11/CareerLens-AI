import json
import os

import faiss
import numpy as np



VECTORSTORE_DIRECTORY = "vectorstore"

INDEX_PATH = os.path.join(
    VECTORSTORE_DIRECTORY,
    "career_index.faiss"
)

METADATA_PATH = os.path.join(
    VECTORSTORE_DIRECTORY,
    "metadata.json"
)
EMBEDDINGS_PATH = os.path.join(
    VECTORSTORE_DIRECTORY,
    "embeddings.npy"
)


os.makedirs(
    VECTORSTORE_DIRECTORY,
    exist_ok=True
)


def save_to_vector_store(
    embeddings,
    chunks: list
):

    if len(embeddings) == 0:
        raise ValueError(
            "No embeddings were provided."
        )

    if len(embeddings) != len(chunks):
        raise ValueError(
            "The number of embeddings and "
            "chunks must be equal."
        )

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    faiss.normalize_L2(
        embeddings
    )

    embedding_dimension = (
        embeddings.shape[1]
    )

    # Load the existing index if it exists
    if os.path.exists(INDEX_PATH):

        index = faiss.read_index(
            INDEX_PATH
        )

        if index.d != embedding_dimension: # Check if the new embeddings have the same dimension as the existing index
            raise ValueError(
                "The new embeddings have a "
                "different dimension."
            )

    else:

        index = faiss.IndexFlatIP(
            embedding_dimension
        )

    # Load existing metadata if it exists
    if os.path.exists(METADATA_PATH):

        with open(
            METADATA_PATH,
            "r",
            encoding="utf-8"
        ) as metadata_file:

            existing_metadata = json.load(
                metadata_file
            )

    else:

        existing_metadata = []

    vectors_before = index.ntotal   
    if os.path.exists(
        EMBEDDINGS_PATH
    ):
        existing_embeddings = np.load(
            EMBEDDINGS_PATH 
        )
        embeddings = np.vstack(
            (
            existing_embeddings,
            embeddings
            )
        )
    # Add new embeddings to existing index
    index.add(
        embeddings[
            vectors_before: 
        ]
    )

    # Add new chunks after old metadata
    existing_metadata.extend(
        chunks
    )

    # Save the updated FAISS index
    faiss.write_index(
        index,
        INDEX_PATH
    )
    np.save(
        EMBEDDINGS_PATH,
        embeddings
    )

    # Save the updated metadata
    with open(
        METADATA_PATH,
        "w",
        encoding="utf-8"
    ) as metadata_file:

        json.dump(
            existing_metadata,
            metadata_file,
            ensure_ascii=False,
            indent=4
        )

    return {
        "new_vectors_added": (
            len(embeddings)
        ),
        "previous_vectors": (
            vectors_before
        ),
        "total_vectors_stored": (
            index.ntotal
        ),
        "embedding_dimension": (
            embedding_dimension
        )
    }
    
def search_vector_store(
    query_embedding,
    top_k: int = 5
):

    if not os.path.exists(INDEX_PATH):
        raise FileNotFoundError(
            "FAISS index was not found. "
            "Please upload a PDF first."
        )

    if not os.path.exists(METADATA_PATH):
        raise FileNotFoundError(
            "Metadata was not found. "
            "Please upload a PDF first."
        )

    index = faiss.read_index(
        INDEX_PATH
    )

    with open(
        METADATA_PATH,
        "r",
        encoding="utf-8"
    ) as metadata_file:

        metadata = json.load(
            metadata_file
        )

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    faiss.normalize_L2(
        query_embedding
    )

    number_of_results = min(
        top_k,
        index.ntotal
    )

    similarity_scores, vector_indexes = index.search(
        query_embedding,
        number_of_results
    )

    retrieved_chunks = []

    for score, vector_index in zip(
        similarity_scores[0],
        vector_indexes[0]
    ):

        if vector_index == -1:
            continue

        chunk = metadata[
            int(vector_index)
        ].copy()

        chunk["similarity_score"] = float(
            score
        )

        retrieved_chunks.append(
            chunk
        )

    return retrieved_chunks

def delete_document_from_vector_store(
    filename: str
):
    if (
        not os.path.exists(METADATA_PATH)
        or
        not os.path.exists(EMBEDDINGS_PATH)
    ):
        return False

    with open(
        METADATA_PATH,
        "r",
        encoding="utf-8"
    ) as metadata_file:

        metadata = json.load(
            metadata_file
        )

    embeddings = np.load(
        EMBEDDINGS_PATH
    )

    new_metadata = []
    new_embeddings = []

    for i, chunk in enumerate(metadata):

        if chunk["source"] != filename:

            new_metadata.append(
                chunk
            )

            new_embeddings.append(
                embeddings[i]
            )

    if len(new_metadata) == len(metadata):
        return False

    if len(new_embeddings) == 0:

        embedding_dimension = (
            embeddings.shape[1]
        )

        index = faiss.IndexFlatIP(
            embedding_dimension
        )

        np.save(
            EMBEDDINGS_PATH,
            np.empty(
                (
                    0,
                    embedding_dimension
                ),
                dtype="float32"
            )
        )

    else:

        new_embeddings = np.asarray(
            new_embeddings,
            dtype="float32"
        )

        index = faiss.IndexFlatIP(
            new_embeddings.shape[1]
        )

        index.add(
            new_embeddings
        )

        np.save(
            EMBEDDINGS_PATH,
            new_embeddings
        )

    faiss.write_index(
        index,
        INDEX_PATH
    )

    with open(
        METADATA_PATH,
        "w",
        encoding="utf-8"
    ) as metadata_file:

        json.dump(
            new_metadata,
            metadata_file,
            ensure_ascii=False,
            indent=4
        )

    return True