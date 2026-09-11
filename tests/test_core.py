import tempfile
import unittest
from pathlib import Path

from kryezi_site_publisher.core import (
    PublisherError,
    choose_next_port,
    determine_container_port,
    parse_caddy_hosts,
    parse_exposed_ports,
    parse_used_ports,
    resolve_source_path,
    validate_slug,
)


class CoreTests(unittest.TestCase):
    def test_validate_slug_normalizes(self) -> None:
        self.assertEqual(validate_slug("My-Site"), "my-site")

    def test_validate_slug_rejects_invalid(self) -> None:
        for slug in ("-bad", "bad-", "bad.name", "bad_name", ""):
            with self.subTest(slug=slug), self.assertRaises(PublisherError):
                validate_slug(slug)

    def test_source_must_remain_under_allowed_root(self) -> None:
        with tempfile.TemporaryDirectory() as raw_tmp:
            tmp_path = Path(raw_tmp)
            allowed = tmp_path / "allowed"
            allowed.mkdir()
            site = allowed / "site"
            site.mkdir()
            (site / "Dockerfile").write_text("FROM scratch\nEXPOSE 80\n")
            self.assertEqual(resolve_source_path(str(site), [allowed]), site.resolve())

            outside = tmp_path / "outside"
            outside.mkdir()
            (outside / "Dockerfile").write_text("FROM scratch\nEXPOSE 80\n")
            with self.assertRaises(PublisherError):
                resolve_source_path(str(outside), [allowed])

    def test_exposed_port_detection(self) -> None:
        dockerfile = "FROM python:3.14\nEXPOSE 5000/tcp\n"
        self.assertEqual(parse_exposed_ports(dockerfile), {5000})
        self.assertEqual(determine_container_port(dockerfile, None), 5000)
        self.assertEqual(determine_container_port("FROM scratch\n", 8080), 8080)

    def test_ambiguous_exposed_ports_require_explicit_value(self) -> None:
        with self.assertRaises(PublisherError):
            determine_container_port("EXPOSE 80 443\n", None)

    def test_port_allocation_combines_docker_and_caddy(self) -> None:
        docker = "127.0.0.1:8084->80/tcp\n0.0.0.0:8085->5000/tcp"
        caddy = "reverse_proxy localhost:8086\n"
        used = parse_used_ports(docker, caddy)
        self.assertEqual(used, {8084, 8085, 8086})
        self.assertEqual(choose_next_port(used), 8087)

    def test_caddy_hosts_only_returns_concrete_hosts(self) -> None:
        text = "*.kryezi.server {\n}\nexample.kryezi.server {\n}\n"
        self.assertEqual(parse_caddy_hosts(text), {"example.kryezi.server"})


if __name__ == "__main__":
    unittest.main()
