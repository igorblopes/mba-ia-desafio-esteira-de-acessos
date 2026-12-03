import sqlite3


db = sqlite3.connect(":memory:")
db.execute("create table pending (id text primary key, status text)")
db.execute("insert into pending values ('p1', 'waiting')")
first = db.execute("update pending set status='consumed' where id='p1' and status='waiting'").rowcount
second = db.execute("update pending set status='consumed' where id='p1' and status='waiting'").rowcount
print({"first_consumer": first, "second_consumer": second, "expected_http_for_second": 409})
