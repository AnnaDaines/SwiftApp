import Foundation

public struct MetroSeed: Sendable {
    public let lines: [MetroLine]
    public let stations: [MetroStation]
    public let connections: [MetroConnection]
}

public extension MetroSeed {
    static let moscow: MetroSeed = {
        let red = "line_1_red"
        let green = "line_2_green"
        let blue = "line_3_blue"
        let lightBlue = "line_4_light_blue"
        let circle = "line_5_circle"
        let orange = "line_6_orange"
        let purple = "line_7_purple"
        let yellow = "line_8_yellow"

        let lines = [
            MetroLine(id: red, nameRu: "Сокольническая", nameEn: "Sokolnicheskaya", colorHex: "#EF3124", order: 1),
            MetroLine(id: green, nameRu: "Замоскворецкая", nameEn: "Zamoskvoretskaya", colorHex: "#2CB44A", order: 2),
            MetroLine(id: blue, nameRu: "Арбатско-Покровская", nameEn: "Arbatsko-Pokrovskaya", colorHex: "#0072BA", order: 3),
            MetroLine(id: lightBlue, nameRu: "Филёвская", nameEn: "Filyovskaya", colorHex: "#00BFFF", order: 4),
            MetroLine(id: circle, nameRu: "Кольцевая", nameEn: "Koltsevaya", colorHex: "#915133", order: 5),
            MetroLine(id: orange, nameRu: "Калужско-Рижская", nameEn: "Kaluzhsko-Rizhskaya", colorHex: "#F58220", order: 6),
            MetroLine(id: purple, nameRu: "Таганско-Краснопресненская", nameEn: "Tagansko-Krasnopresnenskaya", colorHex: "#8E479B", order: 7),
            MetroLine(id: yellow, nameRu: "Калининская", nameEn: "Kalininskaya", colorHex: "#FFD702", order: 8)
        ]

        let stations = [
            s("red_rokossovsky", red, "Бульвар Рокоссовского", "Bulvar Rokossovskogo", 960, 80, 1, false),
            s("red_cherkizovskaya", red, "Черкизовская", "Cherkizovskaya", 900, 125, 2, false),
            s("red_preobrazhenskaya", red, "Преображенская площадь", "Preobrazhenskaya Ploshchad", 840, 175, 3, false),
            s("red_sokolniki", red, "Сокольники", "Sokolniki", 780, 225, 4, false),
            s("red_krasnoselskaya", red, "Красносельская", "Krasnoselskaya", 735, 255, 5, false),
            s("red_komsomolskaya", red, "Комсомольская", "Komsomolskaya", 800, 280, 6, true),
            s("red_krasnye_vorota", red, "Красные Ворота", "Krasnye Vorota", 735, 320, 7, false),
            s("red_chistye_prudy", red, "Чистые пруды", "Chistye Prudy", 680, 365, 8, true),
            s("red_lubyanka", red, "Лубянка", "Lubyanka", 625, 410, 9, false),
            s("red_okhotny_ryad", red, "Охотный Ряд", "Okhotny Ryad", 565, 450, 10, true),
            s("red_biblioteka", red, "Библиотека им. Ленина", "Biblioteka Imeni Lenina", 505, 490, 11, true),
            s("red_kropotkinskaya", red, "Кропоткинская", "Kropotkinskaya", 440, 530, 12, false),
            s("red_park_kultury", red, "Парк культуры", "Park Kultury", 330, 510, 13, true),
            s("red_frunzenskaya", red, "Фрунзенская", "Frunzenskaya", 255, 560, 14, false),
            s("red_sportivnaya", red, "Спортивная", "Sportivnaya", 185, 610, 15, false),

            s("green_belorusskaya", green, "Белорусская", "Belorusskaya", 520, 190, 1, true),
            s("green_mayakovskaya", green, "Маяковская", "Mayakovskaya", 540, 265, 2, false),
            s("green_tverskaya", green, "Тверская", "Tverskaya", 560, 340, 3, true),
            s("green_teatralnaya", green, "Театральная", "Teatralnaya", 590, 430, 4, true),
            s("green_novokuznetskaya", green, "Новокузнецкая", "Novokuznetskaya", 620, 505, 5, true),
            s("green_paveletskaya", green, "Павелецкая", "Paveletskaya", 630, 620, 6, true),
            s("green_avtozavodskaya", green, "Автозаводская", "Avtozavodskaya", 685, 710, 7, false),
            s("green_tekhnopark", green, "Технопарк", "Tekhnopark", 740, 780, 8, false),
            s("green_kolomenskaya", green, "Коломенская", "Kolomenskaya", 800, 850, 9, false),

            s("blue_kuntsevskaya", blue, "Кунцевская", "Kuntsevskaya", 115, 300, 1, false),
            s("blue_slavyansky", blue, "Славянский бульвар", "Slavyansky Bulvar", 215, 330, 2, false),
            s("blue_park_pobedy", blue, "Парк Победы", "Park Pobedy", 300, 360, 3, true),
            s("blue_kievskaya", blue, "Киевская", "Kievskaya", 320, 350, 4, true),
            s("blue_smolenskaya", blue, "Смоленская", "Smolenskaya", 405, 385, 5, false),
            s("blue_arbatskaya", blue, "Арбатская", "Arbatskaya", 505, 420, 6, true),
            s("blue_ploshchad", blue, "Площадь Революции", "Ploshchad Revolyutsii", 610, 430, 7, true),
            s("blue_kurskaya", blue, "Курская", "Kurskaya", 860, 400, 8, true),
            s("blue_baumanskaya", blue, "Бауманская", "Baumanskaya", 930, 360, 9, false),
            s("blue_elektrozavodskaya", blue, "Электрозаводская", "Elektrozavodskaya", 1000, 320, 10, false),
            s("blue_semenovskaya", blue, "Семёновская", "Semyonovskaya", 1070, 280, 11, false),
            s("blue_partizanskaya", blue, "Партизанская", "Partizanskaya", 1140, 240, 12, false),

            s("light_mezhdunarodnaya", lightBlue, "Международная", "Mezhdunarodnaya", 250, 370, 1, false),
            s("light_vystavochnaya", lightBlue, "Выставочная", "Vystavochnaya", 280, 400, 2, false),
            s("light_delovoy_tsentr", lightBlue, "Деловой центр", "Delovoy Tsentr", 250, 430, 3, true),
            s("light_kievskaya", lightBlue, "Киевская", "Kievskaya", 330, 365, 4, true),
            s("light_smolenskaya", lightBlue, "Смоленская", "Smolenskaya", 420, 350, 5, false),
            s("light_arbatskaya", lightBlue, "Арбатская", "Arbatskaya", 500, 390, 6, true),
            s("light_alexandrovsky", lightBlue, "Александровский сад", "Aleksandrovsky Sad", 540, 445, 7, true),

            s("circle_krasnopresnenskaya", circle, "Краснопресненская", "Krasnopresnenskaya", 400, 230, 1, true),
            s("circle_belorusskaya", circle, "Белорусская", "Belorusskaya", 520, 190, 2, true),
            s("circle_novoslobodskaya", circle, "Новослободская", "Novoslobodskaya", 650, 210, 3, false),
            s("circle_prospekt_mira", circle, "Проспект Мира", "Prospekt Mira", 720, 245, 4, true),
            s("circle_komsomolskaya", circle, "Комсомольская", "Komsomolskaya", 800, 280, 5, true),
            s("circle_kurskaya", circle, "Курская", "Kurskaya", 860, 400, 6, true),
            s("circle_taganskaya", circle, "Таганская", "Taganskaya", 790, 560, 7, true),
            s("circle_paveletskaya", circle, "Павелецкая", "Paveletskaya", 630, 620, 8, true),
            s("circle_oktyabrskaya", circle, "Октябрьская", "Oktyabrskaya", 500, 620, 9, true),
            s("circle_park_kultury", circle, "Парк культуры", "Park Kultury", 330, 510, 10, true),
            s("circle_kievskaya", circle, "Киевская", "Kievskaya", 320, 350, 11, true),

            s("orange_medvedkovo", orange, "Медведково", "Medvedkovo", 730, 80, 1, false),
            s("orange_babushkinskaya", orange, "Бабушкинская", "Babushkinskaya", 710, 140, 2, false),
            s("orange_vdnh", orange, "ВДНХ", "VDNKh", 690, 200, 3, false),
            s("orange_prospekt_mira", orange, "Проспект Мира", "Prospekt Mira", 720, 245, 4, true),
            s("orange_sukharevskaya", orange, "Сухаревская", "Sukharevskaya", 660, 305, 5, false),
            s("orange_turgenevskaya", orange, "Тургеневская", "Turgenevskaya", 680, 365, 6, true),
            s("orange_kitay_gorod", orange, "Китай-город", "Kitay-gorod", 660, 450, 7, true),
            s("orange_tretyakovskaya", orange, "Третьяковская", "Tretyakovskaya", 610, 540, 8, true),
            s("orange_oktyabrskaya", orange, "Октябрьская", "Oktyabrskaya", 500, 620, 9, true),
            s("orange_shabolovskaya", orange, "Шаболовская", "Shabolovskaya", 460, 690, 10, false),
            s("orange_leninsky", orange, "Ленинский проспект", "Leninsky Prospekt", 430, 760, 11, false),

            s("purple_planernaya", purple, "Планерная", "Planernaya", 160, 110, 1, false),
            s("purple_skhodnenskaya", purple, "Сходненская", "Skhodnenskaya", 220, 160, 2, false),
            s("purple_tushinskaya", purple, "Тушинская", "Tushinskaya", 280, 210, 3, false),
            s("purple_schukinskaya", purple, "Щукинская", "Schukinskaya", 340, 260, 4, false),
            s("purple_oktyabrskoe_pole", purple, "Октябрьское Поле", "Oktyabrskoye Pole", 400, 310, 5, false),
            s("purple_polezhaevskaya", purple, "Полежаевская", "Polezhaevskaya", 450, 360, 6, false),
            s("purple_begovaya", purple, "Беговая", "Begovaya", 485, 310, 7, false),
            s("purple_barrikadnaya", purple, "Баррикадная", "Barrikadnaya", 430, 250, 8, true),
            s("purple_pushkinskaya", purple, "Пушкинская", "Pushkinskaya", 560, 340, 9, true),
            s("purple_kuznetsky", purple, "Кузнецкий Мост", "Kuznetsky Most", 630, 400, 10, true),
            s("purple_kitay_gorod", purple, "Китай-город", "Kitay-gorod", 660, 450, 11, true),
            s("purple_taganskaya", purple, "Таганская", "Taganskaya", 790, 560, 12, true),
            s("purple_proletarskaya", purple, "Пролетарская", "Proletarskaya", 850, 630, 13, false),
            s("purple_volgogradsky", purple, "Волгоградский проспект", "Volgogradsky Prospekt", 910, 700, 14, false),
            s("purple_tekstilshchiki", purple, "Текстильщики", "Tekstilshchiki", 970, 770, 15, false),

            s("yellow_ramenki", yellow, "Раменки", "Ramenki", 120, 610, 1, false),
            s("yellow_lomonosovsky", yellow, "Ломоносовский проспект", "Lomonosovsky Prospekt", 180, 560, 2, false),
            s("yellow_minskaya", yellow, "Минская", "Minskaya", 240, 510, 3, false),
            s("yellow_park_pobedy", yellow, "Парк Победы", "Park Pobedy", 300, 360, 4, true),
            s("yellow_delovoy_tsentr", yellow, "Деловой центр", "Delovoy Tsentr", 250, 430, 5, true),
            s("yellow_tretyakovskaya", yellow, "Третьяковская", "Tretyakovskaya", 610, 540, 6, true),
            s("yellow_marksistskaya", yellow, "Марксистская", "Marksistskaya", 760, 560, 7, true),
            s("yellow_aviamotornaya", yellow, "Авиамоторная", "Aviamotornaya", 900, 620, 8, false),
            s("yellow_novogireevo", yellow, "Новогиреево", "Novogireevo", 1020, 680, 9, false),
            s("yellow_novokosino", yellow, "Новокосино", "Novokosino", 1120, 740, 10, false)
        ]

        var connections: [MetroConnection] = []
        addLine(&connections, red, ["red_rokossovsky", "red_cherkizovskaya", "red_preobrazhenskaya", "red_sokolniki", "red_krasnoselskaya", "red_komsomolskaya", "red_krasnye_vorota", "red_chistye_prudy", "red_lubyanka", "red_okhotny_ryad", "red_biblioteka", "red_kropotkinskaya", "red_park_kultury", "red_frunzenskaya", "red_sportivnaya"])
        addLine(&connections, green, ["green_belorusskaya", "green_mayakovskaya", "green_tverskaya", "green_teatralnaya", "green_novokuznetskaya", "green_paveletskaya", "green_avtozavodskaya", "green_tekhnopark", "green_kolomenskaya"])
        addLine(&connections, blue, ["blue_kuntsevskaya", "blue_slavyansky", "blue_park_pobedy", "blue_kievskaya", "blue_smolenskaya", "blue_arbatskaya", "blue_ploshchad", "blue_kurskaya", "blue_baumanskaya", "blue_elektrozavodskaya", "blue_semenovskaya", "blue_partizanskaya"])
        addLine(&connections, lightBlue, ["light_mezhdunarodnaya", "light_vystavochnaya", "light_delovoy_tsentr", "light_kievskaya", "light_smolenskaya", "light_arbatskaya", "light_alexandrovsky"])
        addLine(&connections, circle, ["circle_krasnopresnenskaya", "circle_belorusskaya", "circle_novoslobodskaya", "circle_prospekt_mira", "circle_komsomolskaya", "circle_kurskaya", "circle_taganskaya", "circle_paveletskaya", "circle_oktyabrskaya", "circle_park_kultury", "circle_kievskaya"])
        addLine(&connections, orange, ["orange_medvedkovo", "orange_babushkinskaya", "orange_vdnh", "orange_prospekt_mira", "orange_sukharevskaya", "orange_turgenevskaya", "orange_kitay_gorod", "orange_tretyakovskaya", "orange_oktyabrskaya", "orange_shabolovskaya", "orange_leninsky"])
        addLine(&connections, purple, ["purple_planernaya", "purple_skhodnenskaya", "purple_tushinskaya", "purple_schukinskaya", "purple_oktyabrskoe_pole", "purple_polezhaevskaya", "purple_begovaya", "purple_barrikadnaya", "purple_pushkinskaya", "purple_kuznetsky", "purple_kitay_gorod", "purple_taganskaya", "purple_proletarskaya", "purple_volgogradsky", "purple_tekstilshchiki"])
        addLine(&connections, yellow, ["yellow_ramenki", "yellow_lomonosovsky", "yellow_minskaya", "yellow_park_pobedy", "yellow_delovoy_tsentr", "yellow_tretyakovskaya", "yellow_marksistskaya", "yellow_aviamotornaya", "yellow_novogireevo", "yellow_novokosino"])

        [
            ("red_komsomolskaya", "circle_komsomolskaya"), ("red_chistye_prudy", "orange_turgenevskaya"),
            ("red_okhotny_ryad", "green_teatralnaya"), ("red_biblioteka", "light_alexandrovsky"),
            ("red_park_kultury", "circle_park_kultury"), ("green_belorusskaya", "circle_belorusskaya"),
            ("green_tverskaya", "purple_pushkinskaya"), ("green_teatralnaya", "blue_ploshchad"),
            ("green_novokuznetskaya", "orange_tretyakovskaya"), ("green_paveletskaya", "circle_paveletskaya"),
            ("blue_park_pobedy", "yellow_park_pobedy"), ("blue_kievskaya", "circle_kievskaya"),
            ("blue_kievskaya", "light_kievskaya"), ("blue_arbatskaya", "light_arbatskaya"),
            ("blue_kurskaya", "circle_kurskaya"), ("light_delovoy_tsentr", "yellow_delovoy_tsentr"),
            ("circle_krasnopresnenskaya", "purple_barrikadnaya"), ("circle_prospekt_mira", "orange_prospekt_mira"),
            ("circle_taganskaya", "purple_taganskaya"), ("circle_oktyabrskaya", "orange_oktyabrskaya"),
            ("orange_kitay_gorod", "purple_kitay_gorod"), ("orange_tretyakovskaya", "yellow_tretyakovskaya"),
            ("yellow_marksistskaya", "purple_taganskaya")
        ].forEach { addTransfer(&connections, $0.0, $0.1) }

        return MetroSeed(lines: lines, stations: stations, connections: connections)
    }()
}

private func s(
    _ id: String,
    _ lineId: String,
    _ ru: String,
    _ en: String,
    _ x: Double,
    _ y: Double,
    _ order: Int,
    _ interchange: Bool
) -> MetroStation {
    MetroStation(
        id: id,
        lineId: lineId,
        nameRu: ru,
        nameEn: en,
        x: x,
        y: y,
        order: order,
        isInterchange: interchange,
        accessibility: makeAccessibility(id: id, order: order, interchange: interchange)
    )
}

func makeAccessibility(id: String, order: Int, interchange: Bool) -> StationAccessibility {
    let elevated = id.contains("park_pobedy") || id.contains("delovoy") || id.contains("kievskaya")
    let oldCenter = id.contains("biblioteka") || id.contains("okhotny") || id.contains("teatralnaya") || id.contains("kuznetsky")
    let stairsScore = oldCenter ? 7.0 : (interchange ? 4.0 : Double((order % 4) + 1))
    return StationAccessibility(
        hasElevator: elevated || order % 5 == 0,
        hasEscalator: interchange || order % 2 == 0,
        hasStairs: !elevated,
        hasTactileNavigation: !oldCenter && order % 3 != 1,
        hasWideGate: elevated || order % 4 == 0,
        hasStaffHelp: interchange || order % 6 == 0,
        stairsScore: stairsScore,
        transferComplexity: interchange ? (oldCenter ? 6.0 : 3.0) : 1.0,
        platformGap: oldCenter ? 4.0 : Double(order % 3)
    )
}

private func addLine(_ connections: inout [MetroConnection], _ lineId: String, _ stationIds: [String]) {
    guard stationIds.count > 1 else { return }
    for index in 0..<(stationIds.count - 1) {
        addConnection(&connections, stationIds[index], stationIds[index + 1], lineId, 1.0, false)
    }
}

private func addTransfer(_ connections: inout [MetroConnection], _ from: String, _ to: String) {
    addConnection(&connections, from, to, "transfer", 0.2, true)
}

private func addConnection(
    _ connections: inout [MetroConnection],
    _ from: String,
    _ to: String,
    _ lineId: String,
    _ baseCost: Double,
    _ isTransfer: Bool
) {
    connections.append(MetroConnection(fromStationId: from, toStationId: to, lineId: lineId, baseCost: baseCost, isTransfer: isTransfer))
    connections.append(MetroConnection(fromStationId: to, toStationId: from, lineId: lineId, baseCost: baseCost, isTransfer: isTransfer))
}
