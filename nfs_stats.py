#!/bin/python3

import json
import os
from pprint import pprint
from unittest import result

nfs_opnum4 = {
    "RESERVED_1": 0,
    "RESERVED_2": 1,
    "RESERVED_3": 2,
    "ACCESS": 3,
    "CLOSE": 4,
    "COMMIT": 5,
    "CREATE": 6,
    "DELEGPURGE": 7,
    "DELEGRETURN": 8,
    "GETATTR": 9,
    "GETFH": 10,
    "LINK": 11,
    "LOCK": 12,
    "LOCKT": 13,
    "LOCKU": 14,
    "LOOKUP": 15,
    "LOOKUPP": 16,
    "NVERIFY": 17,
    "OPEN": 18,
    "OPENATTR": 19,
    "OPEN_CONFIRM": 20,
    "OPEN_DOWNGRADE": 21,
    "PUTFH": 22,
    "PUTPUBFH": 23,
    "PUTROOTFH": 24,
    "READ": 25,
    "READDIR": 26,
    "READLINK": 27,
    "REMOVE": 28,
    "RENAME": 29,
    "RENEW": 30,
    "RESTOREFH": 31,
    "SAVEFH": 32,
    "SECINFO": 33,
    "SETATTR": 34,
    "SETCLIENTID": 35,
    "SETCLIENTID_CONFIRM": 36,
    "VERIFY": 37,
    "WRITE": 38,
    "RELEASE_LOCKOWNER": 39,
    # /* nfs41 */
    "BACKCHANNEL_CTL": 40,
    "BIND_CONN_TO_SESSION": 41,
    "EXCHANGE_ID": 42,
    "CREATE_SESSION": 43,
    "DESTROY_SESSION": 44,
    "FREE_STATEID": 45,
    "GET_DIR_DELEGATION": 46,
    "GETDEVICEINFO": 47,
    "GETDEVICELIST": 48,
    "LAYOUTCOMMIT": 49,
    "LAYOUTGET": 50,
    "LAYOUTRETURN": 51,
    "SECINFO_NO_NAME": 52,
    "SEQUENCE": 53,
    "SET_SSV": 54,
    "TEST_STATEID": 55,
    "WANT_DELEGATION": 56,
    "DESTROY_CLIENTID": 57,
    "RECLAIM_COMPLETE": 58,
    # /* nfs42 */
    "ALLOCATE": 59,
    "COPY": 60,
    "COPY_NOTIFY": 61,
    "DEALLOCATE": 62,
    "IO_ADVISE": 63,
    "LAYOUTERROR": 64,
    "LAYOUTSTATS": 65,
    "OFFLOAD_CANCEL": 66,
    "OFFLOAD_STATUS": 67,
    "READ_PLUS": 68,
    "SEEK": 69,
    "WRITE_SAME": 70,
    "CLONE": 71,
    # /* xattr support (RFC8276) */
    "GETXATTR": 72,
    "SETXATTR": 73,
    "LISTXATTRS": 74,
    "REMOVEXATTR": 75,
}

nfs_opnum3 = {
    "NULL": 0,
    "GETATTR": 1,
    "SETATTR": 2,
    "LOOKUP": 3,
    "ACCESS": 4,
    "READLINK": 5,
    "READ": 6,
    "WRITE": 7,
    "CREATE": 8,
    "MKDIR": 9,
    "SYMLINK": 10,
    "MKNOD": 11,
    "REMOVE": 12,
    "RMDIR": 13,
    "RENAME": 14,
    "LINK": 15,
    "READDIR": 16,
    "READDIRPLUS": 17,
    "FSSTAT": 18,
    "FSINFO": 19,
    "PATHCONF": 20,
    "COMMIT": 21,
}


def rc_parse(data):
    # RC Reply cache: hits(bad) misses (idempotent) nocache (non-idempotent)
    result = {}
    result["hits"] = data[0]
    result["misses"] = data[1]
    result["nocache"] = data[2]
    return result


def fh_parse(data):
    # FH File Handles: stale, total_lookups, annon_lookups, dirnocache, nodirnocache
    result = {}
    result["stale"] = data[0]
    result["total_lookups"] = data[1]
    result["annon_lookups"] = data[2]
    result["dirnocache"] = data[3]
    result["dirnocache"] = data[4]
    return result


def io_parse(data):
    # IO : read, write (both in bytes. Counter)
    result = {}
    result["read"] = data[0]
    result["write"] = data[1]
    return result


def th_parse(data):
    # TH threads: threads full_cnt (number of times all threads were used), histogram(depricated)
    result = {}
    result["threads"] = data[0]
    result["full_cnt"] = data[1]
    return result


def ra_parse(data):
    # RA Read Ahead Cache: cachesize, 10%....100% (histogram of depth the block was found), notfound (not in rac)
    result = {}
    result["cache_size"] = data[0]
    result["10"] = data[1]
    result["20"] = data[2]
    result["30"] = data[3]
    result["40"] = data[4]
    result["50"] = data[5]
    result["60"] = data[6]
    result["70"] = data[7]
    result["80"] = data[8]
    result["90"] = data[9]
    result["100"] = data[10]
    result["not_found"] = data[11]
    return result


def net_parse(data):
    # net Network stats: netcount,UDPcount, TCPcount, TCPconnect
    result = {}
    result["net_count"] = data[0]
    result["UDP_count"] = data[1]
    result["TCP_count"] = data[2]
    result["TCP_connect"] = data[3]
    return result


def rpc_parse(data):
    # rpc : count, badcnt, badfmt, badauth, badclnt (unused?)
    result = {}
    result["count"] = data[0]
    result["bad_count"] = data[1]
    result["bad_format"] = data[2]
    result["bad_auth"] = data[3]
    return result


def proc2_parse(data):
    # proc2: NFS Stats for NFSv2 not used in anymore
    pass


def proc3_parse(data):
    # proc3 NFS Stats for NFSv3: count, above in opnum3
    result = {}
    metric_count = int(data.pop(0))
    for k in nfs_opnum3:
        v = nfs_opnum3[k]
        if v < metric_count:
            result[k] = data[v]
    return result


def proc4_parse(data):
    # proc4 some stats: not_used, null, compound (this count should equal all the proc4ops added up)
    result = {}
    result["op_count"] = data[2]
    return result


def proc4ops_parse(data):
    # proc4ops: NFSv4 operations stats: count, see nfs_opnum4
    result = {}
    metric_count = int(data.pop(0))
    for k in nfs_opnum4:
        v = nfs_opnum4[k]
        if v < metric_count:
            result[k] = data[v]
    return result


parser = {
    "rc": rc_parse,
    "fh": fh_parse,
    "io": io_parse,
    "th": th_parse,
    "ra": ra_parse,
    "net": net_parse,
    "rpc": rpc_parse,
    "proc2": proc2_parse,
    "proc3": proc3_parse,
    "proc4": proc4_parse,
    "proc4ops": proc4ops_parse,
}


def main():
    data = {}
    if os.path.exists("/proc/net/rpc/nfsd"):
        with open("/proc/net/rpc/nfsd", encoding="utf-8") as f:
            metrics = {}
            for line in f:
                chunks = line.strip().split(" ")
                met_type = chunks.pop(0)
                if met_type in parser:
                    metrics[met_type] = parser[met_type](chunks)
            json_metrics = json.JSONEncoder().encode(metrics)
            print(json_metrics)
    else:
        print("ERROR! NO NFS SERVER FOUND")


if __name__ == "__main__":
    main()
