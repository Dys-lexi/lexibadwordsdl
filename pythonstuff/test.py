from initsql import *
with querywrapper() as query:
    # query.execute(""" SELECT * FROM pg_tablespace""")
#     query.execute(""" SELECT
#     relname,
#     pg_size_pretty(pg_table_size(relid)) AS table_size,
#     pg_size_pretty(pg_indexes_size(relid)) AS index_size,
#     pg_size_pretty(pg_total_relation_size(relid)) AS total_size
# FROM pg_stat_user_tables
# WHERE relname IN ('players', 'playermatchcount');""")
    # print(list(query.fetchall()))
    # query.execute("""
    print("yipeee")
    # EXPLAIN (ANALYZE, BUFFERS)
    # SELECT * FROM noname
    # ORDER BY matchcount DESC NULLS LAST
    # LIMIT %s
    # """,(50,))
    # query.execute("DELETE FROM chat WHERE match_id = %s",(155031198,))
    # query.execute("DELETE FROM chat WHERE match_id = %s",(155038191,))
    # query.execute("DELETE FROM chat WHERE match_id = %s",(155043232,))
    # query.execute("DELETE FROM chat WHERE match_id = %s",(155047478,))
    # query.execute("SELECT match_id FROM match WHERE retrycount = 10 LIMIT 10;")
    # output = query.fetchall()
    # print("e",len(output))
    # print(output[:5])
    # print("meow\n","\n".join(list(map(str,query.fetchall()))))
    # query.commit()
    # for row in query.fetchall():
        # print(row)
    # query.execute("SELECT * FROM events WHERE victim_dropped_souls IS NOT NULL LIMIT 10")
    # query.execute("SELECT COUNT(*) FROM match")
    # print(query.fetchall())
    with querywrapper() as query:
        x = query.stream("SELECT text FROM chat WHERE account_id = %s", (1129969761,))
        for match_id, in x:
            print(match_id)