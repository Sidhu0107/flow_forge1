"""FlowForge S3 Artifacts (Section 9)."""

import logging
from typing import Optional
from datetime import datetime

import aioboto3

from config import settings

logger = logging.getLogger(__name__)


class S3ArtifactStore:
    """S3 artifact store."""

    def __init__(self):
        self.bucket = settings.s3_bucket
        self.session = None

    def _get_session(self):
        """Get boto3 session."""
        if not self.session:
            self.session = aioboto3.Session(
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key,
                region_name=settings.aws_region,
            )
        return self.session

    async def upload_design_doc(self, pipeline_id: str, content: str):
        """Upload design document."""
        path = f"flowforge/{pipeline_id}/design/{datetime.now().timestamp()}/design.md"
        await self._upload(path, content)
        return path

    async def upload_test_report(self, pipeline_id: str, content: str):
        """Upload test report."""
        path = f"flowforge/{pipeline_id}/tests/{datetime.now().timestamp()}/report.txt"
        await self._upload(path, content)
        return path

    async def upload_code_bundle(self, pipeline_id: str, content: bytes):
        """Upload code bundle."""
        path = f"flowforge/{pipeline_id}/code/{datetime.now().timestamp()}/bundle.zip"
        await self._upload(path, content)
        return path

    async def download_artifact(self, path: str) -> bytes:
        """Download artifact."""
        async with self._get_session().client("s3") as s3:
            return await s3.get_object(Bucket=self.bucket, Key=path)["Body"].read()

    async def _upload(self, key: str, content):
        """Upload to S3."""
        if not settings.aws_access_key_id:
            logger.warning("AWS credentials not set, skipping S3")
            return

        try:
            async with self._get_session().client("s3") as s3:
                await s3.put_object(
                    Bucket=self.bucket,
                    Key=key,
                    Body=content,
                )
        except Exception as e:
            logger.warning(f"S3 upload failed: {e}")


# Singleton
artifacts = S3ArtifactStore()


__all__ = ["S3ArtifactStore", "artifacts"]