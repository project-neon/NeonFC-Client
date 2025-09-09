from neonfc_client import NeonFCClient

def main():
    rc = NeonFCClient("localhost", 43210).bind_msg_callback(print).bind_proto_callback(print)
    rc.start()

    input()

if __name__ == "__main__":
    main()