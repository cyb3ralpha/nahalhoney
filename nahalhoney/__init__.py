"""
Database driver setup (runs before Django loads its MySQL backend).

* Uses PyMySQL instead of the C driver `mysqlclient` (no compiler needed on Windows).
* Lets Django 6 run on XAMPP's MariaDB 10.4: relaxes the minimum version check and turns
  off INSERT ... RETURNING (needs MariaDB 10.5) and the native UUID type (needs 10.7).
On MySQL 8 / MariaDB 10.11+ everything behaves exactly like Django's normal backend.
"""
import pymysql

pymysql.version_info = (2, 2, 1, "final", 0)
pymysql.__version__ = "2.2.1"
pymysql.install_as_MySQLdb()

from django.db.backends.mysql.features import DatabaseFeatures  # noqa: E402
from django.utils.functional import cached_property  # noqa: E402


def _mariadb_at_least(*version):
    return cached_property(lambda self: self.connection.mysql_is_mariadb
                           and self.connection.mysql_version >= version)


DatabaseFeatures.minimum_database_version = cached_property(
    lambda self: (10, 4) if self.connection.mysql_is_mariadb else (8, 0))
DatabaseFeatures.can_return_columns_from_insert = _mariadb_at_least(10, 5)
DatabaseFeatures.can_return_rows_from_bulk_insert = _mariadb_at_least(10, 5)
DatabaseFeatures.has_native_uuid_field = _mariadb_at_least(10, 7)
for _name in ("minimum_database_version", "can_return_columns_from_insert",
              "can_return_rows_from_bulk_insert", "has_native_uuid_field"):
    getattr(DatabaseFeatures, _name).__set_name__(DatabaseFeatures, _name)
