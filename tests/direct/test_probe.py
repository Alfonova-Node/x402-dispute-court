def test_flow(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/debug_probe.py")
    direct_vm.sender = direct_alice
    contract.add_probe("hello deal")
    r = contract.get_probe(0)
    print("GET_PROBE:", r)
    print("COUNT:", contract.count_probe())
