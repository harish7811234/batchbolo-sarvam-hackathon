"""Prompt for a key without storing it or putting it on a command line."""
import getpass
import os
import runpy
import warnings

def main():
    if not os.environ.get("SARVAM_API_KEY"):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", getpass.GetPassWarning)
                key = getpass.getpass("Sarvam key (hidden; Enter for offline demo): ").strip()
            if key:
                os.environ["SARVAM_API_KEY"] = key
        except (getpass.GetPassWarning, EOFError):
            print("Hidden input is unavailable. Launch in a normal terminal to set a key; starting offline.")
    print("Live key configured (not verified)." if os.environ.get("SARVAM_API_KEY") else "Offline demo only.")
    try:
        runpy.run_module("app", run_name="__main__")
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        os.environ.pop("SARVAM_API_KEY",None)

if __name__ == "__main__":
    main()
