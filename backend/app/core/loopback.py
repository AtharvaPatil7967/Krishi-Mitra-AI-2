"""Fail-closed Python socket guard for automated local verification."""
from ipaddress import ip_address
import logging
import socket

log = logging.getLogger(__name__)
installed = False


class ExternalNetworkBlocked(OSError):
    pass


def check_host(host):
    if isinstance(host, bytes):
        host = host.decode("ascii", "ignore")
    try:
        allowed = host is None or host == "localhost" or ip_address(host).is_loopback
    except ValueError:
        allowed = False
    if not allowed:
        log.warning("offline_network_blocked transport=python")
        raise ExternalNetworkBlocked("External network is disabled during automated verification.")


def install():
    global installed
    if installed:
        return
    installed = True
    resolve = socket.getaddrinfo
    connect, connect_ex = socket.socket.connect, socket.socket.connect_ex
    sendto = socket.socket.sendto

    def local_resolve(host, *args, **kwargs):
        check_host(host)
        return resolve(host, *args, **kwargs)

    def local_call(operation):
        def call(sock, address):
            if isinstance(address, tuple):
                check_host(address[0])
            return operation(sock, address)
        return call

    def local_sendto(sock, *args):
        if args and isinstance(args[-1], tuple):
            check_host(args[-1][0])
        return sendto(sock, *args)

    def local_dns(operation):
        def call(host):
            check_host(host)
            return operation(host)
        return call

    socket.getaddrinfo = local_resolve
    socket.gethostbyname = local_dns(socket.gethostbyname)
    socket.gethostbyname_ex = local_dns(socket.gethostbyname_ex)
    socket.gethostbyaddr = local_dns(socket.gethostbyaddr)
    socket.socket.connect = local_call(connect)
    socket.socket.connect_ex = local_call(connect_ex)
    socket.socket.sendto = local_sendto
