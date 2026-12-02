import ctypes

dxgi = ctypes.WinDLL("dxgi.dll")

create_factory = dxgi.CreateDXGIFactory1

create_factory.argtypes = [
    ctypes.c_void_p,
    ctypes.POINTER(ctypes.c_void_p)
]

create_factory.restype = ctypes.c_long

print("DXGI library loaded:", dxgi._name)
print("CreateDXGIFactory1 found:", bool(create_factory))