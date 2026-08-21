from datetime import timedelta
from functools import lru_cache
from pathlib import Path
from typing import BinaryIO, Iterator
from uuid import uuid4

from minio import Minio, S3Error
from minio.datatypes import Object
from minio.helpers import ObjectWriteResult

from app.core.config import settings


class MinioUtils:
    def __init__(
        self,
        endpoint: str,
        access_key: str,
        secret_key: str,
        bucket_name: str,
        secure: bool = False,
    ):

        print("endpoint =", endpoint)
        print("endpoint repr =", repr(endpoint))
        print("endpoint type =", type(endpoint))
        print("secure =", secure)

        self.bucket_name = bucket_name

        self.client = Minio(
            endpoint, access_key=access_key, secret_key=secret_key, secure=secure
        )

    def ensure_bucket(self) -> None:
        """
        确保bucket存在
        """
        exists = self.client.bucket_exists(self.bucket_name)

        if not exists:
            self.client.make_bucket(self.bucket_name)

    def upload_local_file(
        self, object_name: str, file_path: str, content_type: str
    ) -> ObjectWriteResult:
        """
        上传本地文件
        """

        return self.client.fput_object(
            self.bucket_name, object_name, file_path, content_type=content_type
        )

    def upload_file(
        self,
        object_name: str,
        data: BinaryIO,
        length: int,
        content_type: str = "application/octet-stream",
    ):
        """
        上传文件流
        """
        return self.client.put_object(
            self.bucket_name, object_name, data, length, content_type
        )

    def file_exists(self, object_name: str) -> bool:
        """
        检查文件是否存在
        """
        try:
            self.client.stat_object(self.bucket_name, object_name)
            return True
        except S3Error as exc:
            if exc.code == "NoSuchKey":
                return False

            raise

    def get_file_info(self, object_name: str) -> Object:
        """
        获取元文件信息
        """
        return self.client.stat_object(self.bucket_name, object_name)

    def delete_file(self, object_name: str) -> None:
        """
        删除文件
        """
        self.client.remove_object(self.bucket_name, object_name)

    def download_file(self, object_name: str, file_path: str) -> Object:
        """
        下载文件
        """
        return self.client.fget_object(self.bucket_name, object_name, file_path)

    def get_presigned_url(
        self, object_name: str, expires: timedelta = timedelta(hours=1),content_type: str = "application/octet-stream"
    ):
        """
        获取预签名url
        """
        return self.client.presigned_get_object(
            self.bucket_name,
            object_name,
            expires=expires,
            response_headers={
                "response-content-type": content_type,
                "response-content-disposition": "inline",
            },
        )

    def list_objects(self, prefix: str) -> Iterator[Object]:
        """
        列出文件
        """
        return self.client.list_objects(self.bucket_name, prefix=prefix, recursive=True)


def generate_object_name(module: str, filename) -> str:
    """
    生成Minio存储对象名称
    """
    suffix = Path(filename).suffix.lower()

    return f"{module}/attachments/{uuid4().hex}{suffix}"


@lru_cache(maxsize=1)
def get_minio_client() -> MinioUtils:
    return MinioUtils(
        settings.MINIO_URL,
        settings.MINIO_ACCOUNT,
        settings.MINIO_PASSWORD,
        settings.MINIO_BUCKET,
    )


minio_client = get_minio_client()
