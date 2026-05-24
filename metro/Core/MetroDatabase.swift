import Foundation
import SQLite3

public enum MetroDatabaseError: Error, LocalizedError {
    case openFailed
    case prepareFailed(String)
    case executeFailed(String)

    public var errorDescription: String? {
        switch self {
        case .openFailed: "Не удалось открыть SQLite-хранилище"
        case let .prepareFailed(message): "SQLite prepare failed: \(message)"
        case let .executeFailed(message): "SQLite execute failed: \(message)"
        }
    }
}

public final class MetroDatabase: @unchecked Sendable {
    private nonisolated(unsafe) var db: OpaquePointer?
    private let encoder = JSONEncoder()
    private let decoder = JSONDecoder()

    public init(path: String? = nil) throws {
        let dbPath = try path ?? Self.defaultPath()
        if sqlite3_open(dbPath, &db) != SQLITE_OK {
            throw MetroDatabaseError.openFailed
        }
        try migrate()
    }

    deinit {
        sqlite3_close(db)
    }

    public func loadProfile() throws -> UserProfile? {
        let sql = "SELECT accessibility_class, weights_json, completed_onboarding FROM profile WHERE id = 1 LIMIT 1;"
        var statement: OpaquePointer?
        try prepare(sql, &statement)
        defer { sqlite3_finalize(statement) }

        guard sqlite3_step(statement) == SQLITE_ROW else { return nil }
        let classRaw = String(cString: sqlite3_column_text(statement, 0))
        let weightsData = Data(String(cString: sqlite3_column_text(statement, 1)).utf8)
        let completed = sqlite3_column_int(statement, 2) == 1
        guard let userClass = AccessibilityClass(rawValue: classRaw) else { return nil }
        let weights = try decoder.decode(AccessibilityWeights.self, from: weightsData)
        return UserProfile(userClass: userClass, weights: weights, completedOnboarding: completed)
    }

    public func saveProfile(_ profile: UserProfile) throws {
        let weightsJSON = String(data: try encoder.encode(profile.weights), encoding: .utf8) ?? "{}"
        let sql = """
        INSERT INTO profile(id, accessibility_class, weights_json, completed_onboarding)
        VALUES(1, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            accessibility_class = excluded.accessibility_class,
            weights_json = excluded.weights_json,
            completed_onboarding = excluded.completed_onboarding;
        """
        var statement: OpaquePointer?
        try prepare(sql, &statement)
        defer { sqlite3_finalize(statement) }
        bindText(statement, 1, profile.userClass.rawValue)
        bindText(statement, 2, weightsJSON)
        sqlite3_bind_int(statement, 3, profile.completedOnboarding ? 1 : 0)
        try step(statement)
    }

    public func loadFavorites() throws -> [FavoriteRoute] {
        let sql = "SELECT id, from_station_id, to_station_id, title, created_at FROM favorite_routes ORDER BY created_at DESC;"
        var statement: OpaquePointer?
        try prepare(sql, &statement)
        defer { sqlite3_finalize(statement) }

        var result: [FavoriteRoute] = []
        while sqlite3_step(statement) == SQLITE_ROW {
            let id = String(cString: sqlite3_column_text(statement, 0))
            let from = String(cString: sqlite3_column_text(statement, 1))
            let to = String(cString: sqlite3_column_text(statement, 2))
            let title = String(cString: sqlite3_column_text(statement, 3))
            let createdAt = Date(timeIntervalSince1970: sqlite3_column_double(statement, 4))
            result.append(FavoriteRoute(id: id, fromStationId: from, toStationId: to, title: title, createdAt: createdAt))
        }
        return result
    }

    public func saveFavorite(_ favorite: FavoriteRoute) throws {
        let sql = """
        INSERT OR REPLACE INTO favorite_routes(id, from_station_id, to_station_id, title, created_at)
        VALUES(?, ?, ?, ?, ?);
        """
        var statement: OpaquePointer?
        try prepare(sql, &statement)
        defer { sqlite3_finalize(statement) }
        bindText(statement, 1, favorite.id)
        bindText(statement, 2, favorite.fromStationId)
        bindText(statement, 3, favorite.toStationId)
        bindText(statement, 4, favorite.title)
        sqlite3_bind_double(statement, 5, favorite.createdAt.timeIntervalSince1970)
        try step(statement)
    }

    public func deleteFavorite(id: String) throws {
        let sql = "DELETE FROM favorite_routes WHERE id = ?;"
        var statement: OpaquePointer?
        try prepare(sql, &statement)
        defer { sqlite3_finalize(statement) }
        bindText(statement, 1, id)
        try step(statement)
    }

    private func migrate() throws {
        try execute("""
        CREATE TABLE IF NOT EXISTS profile(
            id INTEGER PRIMARY KEY CHECK(id = 1),
            accessibility_class TEXT NOT NULL,
            weights_json TEXT NOT NULL,
            completed_onboarding INTEGER NOT NULL
        );
        """)
        try execute("""
        CREATE TABLE IF NOT EXISTS favorite_routes(
            id TEXT PRIMARY KEY,
            from_station_id TEXT NOT NULL,
            to_station_id TEXT NOT NULL,
            title TEXT NOT NULL,
            created_at REAL NOT NULL
        );
        """)
    }

    private func execute(_ sql: String) throws {
        var errorMessage: UnsafeMutablePointer<Int8>?
        if sqlite3_exec(db, sql, nil, nil, &errorMessage) != SQLITE_OK {
            let message = errorMessage.map { String(cString: $0) } ?? "unknown error"
            sqlite3_free(errorMessage)
            throw MetroDatabaseError.executeFailed(message)
        }
    }

    private func prepare(_ sql: String, _ statement: inout OpaquePointer?) throws {
        if sqlite3_prepare_v2(db, sql, -1, &statement, nil) != SQLITE_OK {
            throw MetroDatabaseError.prepareFailed(lastError)
        }
    }

    private func step(_ statement: OpaquePointer?) throws {
        if sqlite3_step(statement) != SQLITE_DONE {
            throw MetroDatabaseError.executeFailed(lastError)
        }
    }

    private func bindText(_ statement: OpaquePointer?, _ index: Int32, _ value: String) {
        sqlite3_bind_text(statement, index, value, -1, unsafeBitCast(-1, to: sqlite3_destructor_type.self))
    }

    private var lastError: String {
        guard let db, let message = sqlite3_errmsg(db) else { return "unknown error" }
        return String(cString: message)
    }

    private static func defaultPath() throws -> String {
        try defaultDirectory()
            .appendingPathComponent("metro.sqlite")
            .path
    }

    public static func resetPersistentStore() throws {
        let directory = try defaultDirectory()
        if FileManager.default.fileExists(atPath: directory.path) {
            try FileManager.default.removeItem(at: directory)
        }
    }

    private static func defaultDirectory() throws -> URL {
        let urls = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)
        let directory = urls[0].appendingPathComponent("SwiftMetro", isDirectory: true)
        try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
        return directory
    }
}
