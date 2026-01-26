"""
Tests for PodcastStorage delete_podcast error handling.
"""
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from backend.storage.podcast_storage import PodcastStorage


class TestDeletePodcastErrorHandling:
    """Tests for delete_podcast method error handling."""

    def test_delete_podcast_returns_false_on_rmtree_failure(self, tmp_backend_root: Path):
        """Test that delete_podcast returns False when shutil.rmtree raises an exception."""
        storage = PodcastStorage(tmp_backend_root)
        podcast_id = "test_podcast_123"
        podcast_dir = storage.get_podcast_dir(podcast_id)
        podcast_dir.mkdir(parents=True, exist_ok=True)

        with patch("shutil.rmtree", side_effect=OSError("Permission denied")):
            result = storage.delete_podcast(podcast_id)

        assert result is False

    def test_delete_podcast_logs_error_on_rmtree_failure(
        self, tmp_backend_root: Path, caplog
    ):
        """Test that delete_podcast logs an error when shutil.rmtree raises an exception."""
        storage = PodcastStorage(tmp_backend_root)
        podcast_id = "test_podcast_456"
        podcast_dir = storage.get_podcast_dir(podcast_id)
        podcast_dir.mkdir(parents=True, exist_ok=True)

        with patch("shutil.rmtree", side_effect=OSError("Permission denied")):
            storage.delete_podcast(podcast_id)

        assert any(
            "Error deleting podcast" in record.message and podcast_id in record.message
            for record in caplog.records
        )

    def test_delete_podcast_returns_false_on_generic_exception(
        self, tmp_backend_root: Path
    ):
        """Test that delete_podcast returns False on any exception during deletion."""
        storage = PodcastStorage(tmp_backend_root)
        podcast_id = "test_podcast_789"
        podcast_dir = storage.get_podcast_dir(podcast_id)
        podcast_dir.mkdir(parents=True, exist_ok=True)

        with patch("shutil.rmtree", side_effect=Exception("Unexpected error")):
            result = storage.delete_podcast(podcast_id)

        assert result is False

    def test_delete_podcast_returns_true_on_success(self, tmp_backend_root: Path):
        """Test that delete_podcast returns True when deletion succeeds."""
        storage = PodcastStorage(tmp_backend_root)
        podcast_id = "test_podcast_success"
        podcast_dir = storage.get_podcast_dir(podcast_id)
        podcast_dir.mkdir(parents=True, exist_ok=True)

        (podcast_dir / "test_file.txt").write_text("test content")

        result = storage.delete_podcast(podcast_id)

        assert result is True
        assert not podcast_dir.exists()
