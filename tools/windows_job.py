"""Run a hidden, below-normal batch process in its own Windows Job Object."""
from __future__ import annotations

import os
import subprocess

# Create the process suspended to close the race between launch and job assignment.
CREATE_SUSPENDED = 0x00000004
BELOW_NORMAL = 0x00004000
NO_WINDOW = 0x08000000
FLAGS = CREATE_SUSPENDED | BELOW_NORMAL | NO_WINDOW


class WindowsAPI:
    """Bind handles, not process names or PIDs. No discovery of unrelated processes."""

    def __init__(self):
        import _winapi
        import ctypes as ct
        from ctypes import wintypes as w

        self.win = _winapi
        kernel = ct.WinDLL("kernel32", use_last_error=True)

        def bind(name, result, *args):
            fn = getattr(kernel, name)
            fn.argtypes = args
            fn.restype = result
            return fn

        self.create = bind("CreateJobObjectW", w.HANDLE, w.LPVOID, w.LPCWSTR)
        self.assign = bind("AssignProcessToJobObject", w.BOOL, w.HANDLE, w.HANDLE)
        self.resume_thread = bind("ResumeThread", w.DWORD, w.HANDLE)
        self.kill = bind("TerminateJobObject", w.BOOL, w.HANDLE, w.UINT)
        self.close = _winapi.CloseHandle
        self.abort_suspended = _winapi.TerminateProcess

    @staticmethod
    def check(value):
        if not value:
            import ctypes as ct
            raise ct.WinError(ct.get_last_error())
        return value

    def new_job(self):
        return self.check(self.create(None, None))

    def launch(self, cmd, cwd, env, log, flags):
        import msvcrt

        with open(os.devnull, "rb") as source:
            stdin, stdout = (msvcrt.get_osfhandle(f.fileno()) for f in (source, log))
            handles = [stdin, stdout]
            startup = subprocess.STARTUPINFO(
                dwFlags=self.win.STARTF_USESTDHANDLES | self.win.STARTF_USESHOWWINDOW,
                wShowWindow=self.win.SW_HIDE, hStdInput=stdin, hStdOutput=stdout,
                hStdError=stdout, lpAttributeList={"handle_list": handles})
            previous = [os.get_handle_inheritable(h) for h in handles]
            try:
                for h in handles:
                    os.set_handle_inheritable(h, True)
                process, thread, _, _ = self.win.CreateProcess(
                    cmd[0], subprocess.list2cmdline(cmd), None, None, True, flags,
                    env, str(cwd), startup)
            finally:
                for h, state in zip(handles, previous):
                    os.set_handle_inheritable(h, state)
            return process, thread

    def attach(self, job, process):
        self.check(self.assign(job, process))

    def resume(self, thread):
        self.check(self.resume_thread(thread) != 0xFFFFFFFF)

    def wait(self, process, millis):
        status = self.win.WaitForSingleObject(process, millis)
        if status == self.win.WAIT_TIMEOUT:
            return None
        if status != self.win.WAIT_OBJECT_0:
            raise OSError("Unexpected wait result")
        return self.win.GetExitCodeProcess(process)

    def terminate(self, job):
        self.check(self.kill(job, 124))


def run_batch(cmd, cwd, env, log, timeout_seconds):
    """Return (exit code, timed out). The parent Python process stays outside the job."""
    api = WindowsAPI()
    job = api.new_job()
    try:
        process, thread = api.launch(cmd, cwd, env, log, FLAGS)
        try:
            try:
                api.attach(job, process)
            except Exception:
                # No user code or child could have run before successful assignment.
                api.abort_suspended(process, 1)
                raise
            try:
                api.resume(thread)
                rc = api.wait(process, timeout_seconds * 1000)
            except Exception:
                api.terminate(job)
                raise
            if rc is not None:
                return rc, False
            api.terminate(job)
            return api.wait(process, 10000), True
        finally:
            api.close(thread)
            api.close(process)
    finally:
        api.close(job)
