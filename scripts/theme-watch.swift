import Foundation

let args = CommandLine.arguments
let script = args.count > 1 ? args[1] : NSString(string: "~/work/config/mac-bootstrap/template/scripts/theme-mode.py").expandingTildeInPath

func sync() {
    let task = Process()
    task.executableURL = URL(fileURLWithPath: "/usr/bin/python3")
    task.arguments = [script, "sync"]
    task.standardOutput = FileHandle.nullDevice
    task.standardError = FileHandle.standardError
    do {
        try task.run()
    } catch {
        FileHandle.standardError.write(Data("theme-watch: \(error)\n".utf8))
    }
}

let center = DistributedNotificationCenter.default()
center.addObserver(
    forName: Notification.Name("AppleInterfaceThemeChangedNotification"),
    object: nil,
    queue: nil
) { _ in
    sync()
}

sync()
RunLoop.main.run()
