// Runs sandboxed before the page: hands it its server and token
// (`window.MEMEX_CONFIG`) and the desktop hooks (`window.memexDesktop`).
// A sandboxed preload can require only "electron": keep this file self-contained.
import { contextBridge, ipcRenderer, type IpcRendererEvent } from "electron";

const config: unknown = ipcRenderer.sendSync("memex:config");
contextBridge.exposeInMainWorld("MEMEX_CONFIG", config);

type Command = { name: string; taskId?: string; path?: string };

contextBridge.exposeInMainWorld("memexDesktop", {
  platform: process.platform,
  project: (): Promise<string> => ipcRenderer.invoke("memex:project"),
  chooseProject: (): Promise<string | null> => ipcRenderer.invoke("memex:choose-project"),
  setProject: (path: string): void => ipcRenderer.send("memex:set-project", path),
  notify: (n: { title: string; body: string; taskId?: string }): void => ipcRenderer.send("memex:notify", n),
  onCommand: (cb: (c: Command) => void): (() => void) => {
    const listener = (_e: IpcRendererEvent, c: Command) => cb(c);
    ipcRenderer.on("memex:command", listener);
    return () => ipcRenderer.removeListener("memex:command", listener);
  },
});
