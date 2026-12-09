import os
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.database import BASE_DIR, Base, get_db, init_db_from_schema
from app.main import app


class TestTransfersApi(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_wiremit.db"
        self.db_url = f"sqlite:///{self.db_path.as_posix()}"

        self.engine = create_engine(
            self.db_url,
            connect_args={"check_same_thread": False},
        )

        @event.listens_for(self.engine, "connect")
        def _set_fk(dbapi_connection, _record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        self.SessionTesting = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

        original_url = os.environ.get("DATABASE_URL")
        self._original_url = original_url
        os.environ["DATABASE_URL"] = self.db_url

        # Initialize schema and seed data into the temporary SQLite database
        import sqlite3

        schema_sql = (BASE_DIR / "schema.sql").read_text(encoding="utf-8")
        conn = sqlite3.connect(str(self.db_path))
        try:
            conn.executescript(schema_sql)
            conn.commit()
        finally:
            conn.close()

        Base.metadata.bind = self.engine

        def override_get_db():
            db = self.SessionTesting()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        self.client = TestClient(app)

    def tearDown(self):
        app.dependency_overrides.clear()
        self.engine.dispose()
        if self._original_url is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = self._original_url
        self.temp_dir.cleanup()

    def test_health_endpoint_returns_ok(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_create_transfer_valid_and_invalid_inputs(self):
        valid_payload = {"customerId": 1, "recipientId": 1, "amount": 50.00}
        valid_res = self.client.post("/transfers", json=valid_payload)
        self.assertEqual(valid_res.status_code, 201)
        data = valid_res.json()
        self.assertEqual(data["status"], "PENDING")
        self.assertAlmostEqual(data["amount"], 50.0)
        self.assertAlmostEqual(data["fee"], 2.0)
        self.assertAlmostEqual(data["total"], 52.0)

        # Invalid amount (below USD 10 minimum)
        low_amount_res = self.client.post(
            "/transfers", json={"customerId": 1, "recipientId": 1, "amount": 5.00}
        )
        self.assertEqual(low_amount_res.status_code, 400)
        self.assertIn("detail", low_amount_res.json())

        # Recipient does not belong to customer
        mismatched_recipient_res = self.client.post(
            "/transfers", json={"customerId": 1, "recipientId": 999, "amount": 50.00}
        )
        self.assertEqual(mismatched_recipient_res.status_code, 400)

    def test_get_and_cancel_transfer_lifecycle(self):
        created = self.client.post(
            "/transfers", json={"customerId": 1, "recipientId": 1, "amount": 100.00}
        ).json()
        transfer_id = created["id"]

        fetched = self.client.get(f"/transfers/{transfer_id}")
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(fetched.json()["id"], transfer_id)

        missing = self.client.get("/transfers/99999")
        self.assertEqual(missing.status_code, 404)

        cancelled = self.client.patch(f"/transfers/{transfer_id}/cancel")
        self.assertEqual(cancelled.status_code, 200)
        self.assertEqual(cancelled.json()["status"], "CANCELLED")

        # Cancelling again must return 409 Conflict
        conflict = self.client.patch(f"/transfers/{transfer_id}/cancel")
        self.assertEqual(conflict.status_code, 409)

    def test_list_customer_transfers_newest_first_and_status_filter(self):
        t1 = self.client.post(
            "/transfers", json={"customerId": 1, "recipientId": 1, "amount": 20.00}
        ).json()
        t2 = self.client.post(
            "/transfers", json={"customerId": 1, "recipientId": 1, "amount": 30.00}
        ).json()
        self.client.patch(f"/transfers/{t1['id']}/cancel")

        all_res = self.client.get("/customers/1/transfers")
        self.assertEqual(all_res.status_code, 200)
        ids = [item["id"] for item in all_res.json()]
        self.assertGreater(ids.index(t2["id"]), -1)
        self.assertLess(ids.index(t2["id"]), ids.index(t1["id"]))

        pending_only = self.client.get("/customers/1/transfers?status=PENDING")
        self.assertEqual(pending_only.status_code, 200)
        self.assertTrue(all(item["status"] == "PENDING" for item in pending_only.json()))


if __name__ == "__main__":
    unittest.main()
