
import ctypes
from ctypes import wintypes
from comtypes import GUID, IUnknown, COMMETHOD, HRESULT


# DXGI adapter description
class DXGI_ADAPTER_DESC1(ctypes.Structure):
    _fields_ = [
        ("Description", wintypes.WCHAR * 128),
        ("VendorId", wintypes.UINT),
        ("DeviceId", wintypes.UINT),
        ("SubSysId", wintypes.UINT),
        ("Revision", wintypes.UINT),
        ("DedicatedVideoMemory", ctypes.c_size_t),
        ("DedicatedSystemMemory", ctypes.c_size_t),
        ("SharedSystemMemory", ctypes.c_size_t),
        ("AdapterLuid", ctypes.c_longlong),
        ("Flags", wintypes.UINT),
    ]


# DXGI Adapter interface
class IDXGIAdapter1(IUnknown):
    _iid_ = GUID("{29038f61-3839-4626-91fd-086879011a05}")

    _methods_ = [
        COMMETHOD(
            [],
            HRESULT,
            "GetDesc1",
            (["out"], ctypes.POINTER(DXGI_ADAPTER_DESC1), "pDesc")
        )
    ]


# DXGI Factory interface
class IDXGIFactory1(IUnknown):
    _iid_ = GUID("{770aae78-f26f-4dba-a829-253c83d1b387}")

    _methods_ = [
        COMMETHOD(
            [],
            HRESULT,
            "EnumAdapters1",
            (["in"], wintypes.UINT, "Adapter"),
            (["out"], ctypes.POINTER(ctypes.POINTER(IDXGIAdapter1)), "ppAdapter")
        )
    ]


def main():
    dxgi = ctypes.WinDLL("dxgi.dll")

    create_factory = dxgi.CreateDXGIFactory1
    create_factory.argtypes = [
        ctypes.POINTER(GUID),
        ctypes.POINTER(ctypes.c_void_p)
    ]
    create_factory.restype = ctypes.c_long

    factory_ptr = ctypes.c_void_p()

    iid = GUID("{770aae78-f26f-4dba-a829-253c83d1b387}")

    result = create_factory(
        ctypes.byref(iid),
        ctypes.byref(factory_ptr)
    )

    if result != 0:
        print("DXGI factory creation failed:", hex(result & 0xFFFFFFFF))
        return

    factory = ctypes.cast(
        factory_ptr,
        ctypes.POINTER(IDXGIFactory1)
    )

    print("\n========== GAMEPULSE DXGI ADAPTERS ==========")

    index = 0

    while True:
        adapter_ptr = ctypes.POINTER(IDXGIAdapter1)()

        try:
            factory.EnumAdapters1(index, ctypes.byref(adapter_ptr))
        except Exception:
            break

        if not adapter_ptr:
            break

        desc = DXGI_ADAPTER_DESC1()
        adapter_ptr.GetDesc1(ctypes.byref(desc))

        luid = ctypes.c_ulonglong.from_buffer_copy(
            bytes(desc.AdapterLuid)
        ).value

        high = (luid >> 32) & 0xFFFFFFFF
        low = luid & 0xFFFFFFFF

        print(f"\nGPU {index}: {desc.Description}")
        print(f"Vendor ID: 0x{desc.VendorId:04X}")
        print(f"Device ID: 0x{desc.DeviceId:04X}")
        print(f"LUID: 0x{high:08X}_0x{low:08X}")
        print(
            "Dedicated memory:",
            round(desc.DedicatedVideoMemory / (1024 ** 2)),
            "MB"
        )

        adapter_ptr.Release()
        index += 1

    factory.Release()


if __name__ == "__main__":
    main()
