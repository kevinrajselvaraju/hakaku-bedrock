# Bedrock Knowledge Bases: not built (checked 5 Dec 2026)

**Decision:** keep sending the verified facts in the prompt. The AWS documentation does not show Knowledge Bases as usable in ap-southeast-5 (Malaysia), where this app runs.

## What the AWS documentation shows

| Question | Finding | Source |
|---|---|---|
| Retrieve endpoint (`bedrock-agent-runtime`) in ap-southeast-5 | Not listed | [Bedrock endpoints](https://docs.aws.amazon.com/general/latest/gr/bedrock.html) |
| Knowledge Base creation endpoint (`bedrock-agent`) in ap-southeast-5 | Not listed | same page |
| ap-southeast-5 on the Knowledge Bases supported models page | Not mentioned | [Supported models and Regions](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-supported.html) |
| Embedding model usable from ap-southeast-5 | None found, in-region or cross-region (Titan Text V2, Cohere Embed v3 and v4) | same page and [model compatibility](https://docs.aws.amazon.com/bedrock/latest/userguide/models-region-compatibility.html) |
| Vector store | Amazon S3 Vectors is listed for ap-southeast-5; it would be the low-cost choice | [S3 Vectors Regions](https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-regions-quotas.html) |

These pages do not say "not supported" in words; the finding is that Malaysia is absent from the lists. Nothing was tried in an AWS account. To confirm, open the Bedrock console in ap-southeast-5 and see whether a Knowledge Base can be created.

## Options not taken

- **Knowledge Base in Singapore or Sydney.** The user's situation would be sent to a second service in another country for retrieval. That changes what the app tells users about their data, so the team has to decide it first.
- **Our own embeddings with S3 Vectors.** It still needs an embedding model that can be called from Malaysia.

## Size today

1,234 verified facts in 108 files, about 540,000 characters (6 Dec 2026). A request no longer carries all of it: `backend/factpick.py` sends the files for the chosen area plus up to 6 picked by a short model call. The limit to watch is whether the picker finds the right file; check it with `python evals/pick_recall.py`.

## Check again when

AWS lists ap-southeast-5 for Knowledge Bases, or the file picker starts missing files or costing too much.
