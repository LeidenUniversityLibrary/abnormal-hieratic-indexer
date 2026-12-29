from io import BytesIO
from unittest.mock import patch

import pytest
import requests

from abnormal_hieratic_indexer.index_annotations import Indexer, main


def test_create_indexer():
    with pytest.raises(TypeError):
        indexer = Indexer()


def test_invalid_annotation_json(monkeypatch, caplog):
    monkeypatch.setattr("sys.argv", ["abhier-indexer", "https://sas.example", "https://es.example"])
    response = requests.Response()
    response.status_code = 200
    response.raw = BytesIO(b"<html>Service unavailable</html>")

    with patch("requests.Session", autospec=True) as session:
        session.return_value.get.return_value = response
        with pytest.raises(SystemExit) as exc:
            main()

    assert exc.value.code == 1
    assert caplog.records[-1].levelname == "ERROR"
    assert "Invalid JSON response at line 1 column 1" in caplog.text
    session.return_value.put.assert_not_called()
