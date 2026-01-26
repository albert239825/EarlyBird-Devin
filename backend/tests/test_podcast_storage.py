"""
Tests for PodcastStorage class.
"""
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from backend.storage.podcast_storage import PodcastStorage


class TestDeletePodcastErrorHandling:
    """Tests for delete_podcast error handling."""

    def test_delete_podcast_returns_false_on_rmtree_failure(self, tmp_backend_root: Path):
        """Test that delete_podcast returns False when shutil.rmtree raises an exception."""
        storage = PodcastStorage(tmp_backend_root)
        
        podcast_id = "test_podcast_123"
        podcast_dir = storage.get_podcast_dir(podcast_id)
        podcast_dir.mkdir(parents=True, exist_ok=True)
        
        with patch("shutil.rmtree") as mock_rmtree:
            mock_rmtree.side_effect = PermissionError("Permission denied")
            
            result = storage.delete_podcast(podcast_id)
            
            assert result is False
            mock_rmtree.assert_called_once_with(podcast_dir)

    def test_delete_podcast_logs_error_on_rmtree_failure(self, tmp_backend_root: Path):
        """Test that delete_podcast logs an error when shutil.rmtree raises an exception."""
        storage = PodcastStorage(tmp_backend_root)
        
        podcast_id = "test_podcast_456"
        podcast_dir = storage.get_podcast_dir(podcast_id)
        podcast_dir.mkdir(parents=True, exist_ok=True)
        
        with patch("shutil.rmtree") as mock_rmtree, \
             patch("backend.storage.podcast_storage.logger") as mock_logger:
            mock_rmtree.side_effect = OSError("Filesystem error")
            
            result = storage.delete_podcast(podcast_id)
            
            assert result is False
            mock_logger.exception.assert_called_once()
            call_args = mock_logger.exception.call_args[0][0]
            assert "Error deleting podcast" in call_args
            assert podcast_id in call_args

    def test_delete_podcast_handles_various_filesystem_errors(self, tmp_backend_root: Path):
        """Test that delete_podcast handles various filesystem errors gracefully."""
        storage = PodcastStorage(tmp_backend_root)
        
        podcast_id = "test_podcast_789"
        podcast_dir = storage.get_podcast_dir(podcast_id)
        podcast_dir.mkdir(parents=True, exist_ok=True)
        
        error_types = [
            PermissionError("Access denied"),
            OSError("Device or resource busy"),
            IOError("I/O error occurred"),
        ]
        
        for error in error_types:
            with patch("shutil.rmtree") as mock_rmtree:
                mock_rmtree.side_effect = error
                
                result = storage.delete_podcast(podcast_id)
                
                assert result is False, f"Expected False for {type(error).__name__}"
