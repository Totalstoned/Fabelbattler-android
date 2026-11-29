import ast, re, sys
from pathlib import Path

path = Path(sys.argv[1] if len(sys.argv) > 1 else 'app/src/main/assets/index3d.html')
src = path.read_text(encoding='utf-8')

def extract_block(name):
    marker = 'const ' + name + ' = {'
    start = src.find(marker)
    if start < 0:
        raise SystemExit('Block fehlt: ' + name)
    i = src.find('{', start)
    depth = 0
    quote = None
    escaped = False
    for j in range(i, len(src)):
        c = src[j]
        if quote:
            if escaped:
                escaped = False
            elif c == '\\':
                escaped = True
            elif c == quote:
                quote = None
            continue
        if c in '"\'`':
            quote = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i + 1:j]
    raise SystemExit('Block nicht geschlossen: ' + name)

def field(body, key):
    m = re.search(r'\b' + re.escape(key) + r'\s*:\s*"((?:\\.|[^"\\])*)"', body)
    return m.group(1) if m else None

def keys(body):
    result = set()
    depth = 0
    quote = None
    escaped = False
    i = 0
    while i < len(body):
        c = body[i]
        if quote:
            if escaped:
                escaped = False
            elif c == '\\':
                escaped = True
            elif c == quote:
                quote = None
            i += 1
            continue
        if c in '"\'`':
            quote = c
            i += 1
            continue
        if c in '{[(':
            depth += 1
            i += 1
            continue
        if c in '}])':
            depth -= 1
            i += 1
            continue
        if depth == 0 and (c.isalnum() or c == '_'):
            m = re.match(r'[A-Za-z0-9_ÄÖÜäöüß]+', body[i:])
            if m:
                key = m.group(0)
                j = i + len(key)
                while j < len(body) and body[j].isspace():
                    j += 1
                if j < len(body) and body[j] == ':':
                    result.add(key)
                i = j
                continue
        i += 1
    return result

roster = {}
base_block = extract_block('ROSTER')
for m in re.finditer(r'^\s*([A-Za-z0-9_]+):\{(.*)\},?\s*$', base_block, re.M):
    key, body = m.group(1), m.group(2)
    roster[key] = {
        'name': field(body, 'name'),
        'role': field(body, 'role'),
        'cls': field(body, 'cls'),
        'cls2': field(body, 'cls2'),
        'ability': field(body, 'ability'),
        'race': 'Kaiju' if field(body, 'cls') == 'Kaiju' else 'Folklore',
    }

race = None
pack_block = extract_block('RACE_PACKS')
for line in pack_block.splitlines():
    header = re.match(r'^\s*([A-Za-z0-9_ÄÖÜäöü]+)\s*:\s*\[\s*$', line)
    if header:
        race = header.group(1)
        continue
    entry = re.match(r'^\s*(\[.*\]),?\s*$', line)
    if not entry or not race:
        continue
    e = ast.literal_eval(entry.group(1))
    roster[e[0]] = {'name': e[1], 'role': e[3], 'cls': e[4], 'cls2': e[5], 'ability': e[10], 'race': race}

spells = set(re.findall(r'^\s*([A-Za-z0-9_]+):S\(', extract_block('SPELLS'), re.M))
roles = keys(extract_block('ROLE_META'))
classes = keys(extract_block('CLASS_META'))
races = keys(extract_block('RACE_META'))
descs = keys(extract_block('ABILITY_DESC'))
innate = keys(extract_block('INNATE'))
ability_spell = {}
for k, v in re.findall(r'([A-Za-z0-9_]+)\s*:\s*"([A-Za-z0-9_]+)"', extract_block('ABILITY_SPELL')):
    ability_spell[k] = v
spell_override = {}
for k, v in re.findall(r'([A-Za-z0-9_]+)\s*:\s*"([A-Za-z0-9_]+)"', extract_block('SPELL_OVERRIDE')):
    spell_override[k] = v
styles = keys(extract_block('MONSTER_STYLE'))
statuses = keys(extract_block('STATUS_META'))
auras = keys(extract_block('AURA_DEFS'))
traits = {}
for key, body in re.findall(r'([A-Za-z0-9_]+)\s*:\s*\{([^}]*)\}', extract_block('UNIT_TRAITS')):
    m = re.search(r'aura\s*:\s*"([A-Za-z0-9_]+)"', body)
    traits[key] = m.group(1) if m else None

problems = []
if len(roster) != 123:
    problems.append('Einheiten: erwartet 123, gefunden ' + str(len(roster)))
if len(spells) != 51:
    problems.append('Zauber: erwartet 51, gefunden ' + str(len(spells)))
for key in ['oma', 'opa', 'feuerwehr', 'kampftruppe', 'soldat', 'missionar',
            'sanitaeter', 'rebelle', 'armee', 'bundeswehr', 'soeldner',
            'feuerwehrwagen', 'krankenwagen', 'panzer', 'hubschrauber',
            'kampfflugzeug', 'drohne', 'teddy']:
    if key not in roster or roster[key]['ability'] != 'biss':
        problems.append('Gegner-Wesen fehlt oder hat keine Biss-Fähigkeit: ' + key)
for token in ['ENEMY_ONLY', 'FOE_KEYS', 'const ALL_KEYS = Object.keys(ROSTER).filter', 'biss:S("Biss"']:
    if token not in src:
        problems.append('Gegner-exkluse Wesen fehlen: ' + token)
if any(u['race'] == 'Barbar' for u in roster.values()):
    problems.append('Barbar-Rasse ist noch im Roster vorhanden')
if sum(1 for u in roster.values() if u['race'] == 'Krypto') < 10:
    problems.append('Kryptozoologie-Pack ist unvollständig')
for key in ['schrecken', 'schwarmruf']:
    if key not in descs or key not in innate or key not in ability_spell:
        problems.append('Neue Fähigkeit unvollständig: ' + key)
core = re.search(r'const CORE_UNITS = \[(.*?)\];', src)
core_keys = re.findall(r'"([A-Za-z0-9_]+)"', core.group(1)) if core else []
if core_keys != ['bigfoot', 'chupacabra', 'fee']:
    problems.append('CORE_UNITS: erwartet bigfoot/chupacabra/fee, gefunden ' + str(core_keys))
core_roles = {'bigfoot': 'TANK', 'chupacabra': 'DPS', 'fee': 'HEALER'}
for key, role in core_roles.items():
    if key not in roster or roster[key]['role'] != role:
        problems.append('CORE_UNITS: ' + key + ' ist kein ' + role)
mob_cap = re.search(r'const MOB_CAP = (\d+);', src)
if not mob_cap or int(mob_cap.group(1)) != 500:
    problems.append('MOB_CAP: erwartet 500')
for token in ['const LEVEL_RUSH_WAVE = 10;', 'cleared >= LEVEL_RUSH_WAVE']:
    if token not in src:
        problems.append('Level-100-Pfad fehlt: ' + token)
for token in ['const HUMAN_TECH = {', 'const HUMAN_COUNTER = {', 'const FAMILY_SIG = {',
              'const HUMAN_MOB_KEYS = [', 'const MONSTER_MOB_KEYS = [',
              'const HUMAN_SUPERIORITY_MAX = 20;', 'function humanSuperiority(wave)',
              'function countHumans(b)', 'function countMonsters(b)',
              'panzer:{name:"Panzer"', 'feuerwehr:{name:"Feuerwehrwagen"',
              'a.shape === "tank"', 'a.shape === "truck"']:
    if token not in src:
        problems.append('Menschen-Technik/Panzer/Überzahl fehlt: ' + token)

for token in ['const GRID = {cols:18,rows:14};', 'const MAP_SPEED = 2.2;',
              '(0.4+u.spd*0.5)*MAP_SPEED*dt', 'const DEFAULT_VIEW = 14.5;']:
    if token not in src:
        problems.append('Grosse Karte fehlt: ' + token)
for token in ['const ORIGIN_META = {', 'function unitOrigin(key)', 'function drawPortraitCanvas(key)',
              'function portraitCanvas(key)', 'function portraitUrl(key)', 'function makePortraitSprite(key)',
              'class="portrait"', 'makePortraitSprite(u.key)', 'ORIGIN_META[unitOrigin(key)].label']:
    if token not in src:
        problems.append('Wesen-Grafiken aus aller Welt fehlen: ' + token)
for key in ['kappa','babajaga','anansi','quetzalcoatl','ammit','tengu','selkie','yama','oni','mamiwata']:
    if key not in roster or key not in styles:
        problems.append('Neues Wesen aus aller Welt fehlt: ' + key)
for key in ['gamera','gyaos','anguirus','kumonga','destoroyah','reineke','rotkaeppchen','dornroeschen','bremer','till']:
    if key not in roster or key not in styles:
        problems.append('Kaiju-/Fabelwesen fehlt: ' + key)
for key in ['zwergenkrieger','zwergenbaumeister','zwergenschmied','zwergenheiler','zwergenjaeger','zwergenwaechter','zwergenbarde','zwergenalchemist','zwergenminenhaupt','zwergenrunenmeister']:
    if key in roster:
        problems.append('Zu normales Zwergenwesen noch im Roster: ' + key)
biomes_start = src.find('const ARENA_BIOMES = [')
biomes = src[biomes_start:src.find('];',biomes_start)] if biomes_start >= 0 else ''
if biomes.count('label:') != 8:
    problems.append('Arena-Habitate: erwartet 8, gefunden ' + str(biomes.count('label:')))
if biomes.count('water:true') < 2:
    problems.append('Wasser-Habitate fehlen')
for token in ['function arenaBiome(wave)', 'function applyArenaBiome(wave)',
              'function makeMapLayout(wave,salt)', 'function prepareMap(wave,salt)',
              'arenaPalette = {base:base.material', 'prepareMap(G.wave);',
              'const biome = prepareMap(G.wave);', 'prepareMap(1,0);',
              'const ATTACK_MODES = ["einzel","paar","trio","schwarm","zwei-seiten"];',
              'const ATTACK_MODE_LABEL = {', 'ATTACK_MODE_LABEL[MAP_LAYOUT.mode]',
               'const TOWN_CORNERS = [', 'const HABITAT_SCALE = {',
              'function attackFormation(index,side,layout)',
              'function buildTownStructures(layout)', 'waterMesh = new THREE.Mesh(',
              'if(b.time < (u.arrivalDelay||0)) return;']:
    if token not in src:
        problems.append('Zufallskarte/Wasser/Angriffsformation fehlt: ' + token)
for token in ['const COVER_HEIGHT = {', 'let TOWN_CELL_BY_KEY = new Map();',
              'function coverHeight(u)', 'function coverRangeBonus(u)', 'function coverReduction(u)',
              'HUMAN_AGGRO+coverRangeBonus(u)',
              'const reach = u.isHuman ? 0.9+coverRangeBonus(u) : 0.9;',
              'human:0.27', 'Die Front zum', 'const floor = new THREE.Mesh(',
              'function refreshTownCover(layout)', 'const houses = 5+Math.floor(r()*5)',
              'const trenches = 4+Math.floor(r()*4)', 'const walls = 3+Math.floor(r()*4)',
              'let wildLayer = null;', 'function buildWilderness(layout)',
              'buildWilderness(layout);', 'cell.height||COVER_HEIGHT',
              'let propsLayer = null;', 'function buildCityProps(layout)',
              'buildCityProps(layout);', 'Straßenlaternen', 'Ausgebrannte Fahrzeuge',
              'Rauch über eingestürzten Häusern', 'const cached = new Set(Object.values(CC0_TEXTURE_CACHE))',
              'function addClaws(parent,mat,y,z,sep,size)', 'claw.userData = {claw:true}',
              'Japanische Laden-/Warnschilder', 'sign.userData = {sign:true}',
              'Zebrastreifen', 'crossing:true', 'highrise:true',
              'Leuchtende Nähte zwischen den Rückenplatten',
              'const VEHICLE_VARIANTS = {panzer:1,feuerwehrwagen:1,krankenwagen:1,hubschrauber:1,kampfflugzeug:1,drohne:1}',
              'function buildVehicle(model,s,bodyMat,variant)', 'vehicle:true,variant:variant',
              'rotor:true', 'userData = {pylon:true}', 'userData = {crane:true}',
              'userData={container:true}', 'powerline:true',
              'const skylineLayer = new THREE.Group()', 'function skylineWindowTexture()',
              'function buildSkyline(layout)', 'userData = {skyline:true}',
              'skylineGlow:true', 'skylineWindows.forEach(o =>', 'skylineBillboard:true',
              'function spawnDustAt(gx,gy)', 'cloud.userData = {dust:true}',
              'gravity:0.25', '(p.gravity === undefined ? 2.4 : p.gravity)',
              'garrison:null', 'function atGarrison(u)', 'function assignGarrisons()',
              'function refreshGarrisonMarkers()', 'function garrisonHold(u,b)',
              'if(garrisonLayer) clearGroup(garrisonLayer)', 'assignGarrisons();',
              'guardCell ? (guardCell.kind === "tower"', 'const garrisonY = u.garrison && atGarrison(u) ?']:
    if token not in src:
        problems.append('Prozedurale Stadt/Wildnis/Requisiten/3D-Details/Hoehen-Deckung fehlt: ' + token)
for token in ['label:"Verstärker"', 'SPECIAL:{', 'label:"Sonderwesen"',
              'ROSTER.mothra.role = "SPECIAL"', 'Mothra-Zwillinge']:
    if token not in src:
        problems.append('Rollen Heiler/DPS/Tank/Verstärker/Sonderwesen fehlen: ' + token)

for token in ['const START_TEAM_MIN = 3;', 'const TEAM_GROWTH_CAP = 10;', 'if(G.team.length < G.teamSize && G.gold >= 2){ openDraft(); return; }',
              'start.disabled = G.team.length < G.teamSize && G.gold >= 2;',
              'const REROLL_BASE = 2;', 'const REROLL_MAX = 4;', 'function rerollCost()',
              'Math.min(REROLL_BASE+rerollCount,REROLL_MAX)', 'rerollCount = 0;',
              'G.teamSize++', 'openDraft();', 'Reroll "+rerollCost()+" Gold']:
    if token not in src:
        problems.append('Startauswahl/Teamwachstum/Reroll 2-3-4 fehlt: ' + token)
if 'Reroll 1 Gold' in src:
    problems.append('Alter Reroll-Preis (1 Gold) ist noch im UI vorhanden')
status_shape_block = extract_block('STATUS_SHAPES')
status_shapes = keys(status_shape_block)
for shape in ['danger', 'control', 'boost']:
    if shape not in status_shapes:
        problems.append('Status-Form fehlt: ' + shape)
segments = re.findall(r'\bsegments\s*:\s*(\d+)', status_shape_block)
if len(segments) != 3 or len(set(segments)) != 3:
    problems.append('Status-Formen brauchen drei verschiedene Segmentzahlen')
status_meta_block = extract_block('STATUS_META')
for status_key in statuses:
    if not re.search(r'\b' + re.escape(status_key) + r'\s*:\s*\{[^{}]*\bshape\s*:\s*"(?:danger|control|boost)"', status_meta_block):
        problems.append('Status ohne Form (farbblind nicht unterscheidbar): ' + status_key)
for token in ['const STATUS_RING_GEOMETRIES = {}', 'function dominantStatusKey', 'function statusShapeLegend',
              'Ringformen im Feld: ${statusShapeLegend()}']:
    if token not in src:
        problems.append('Status-Formen im Feld/UI fehlen: ' + token)
for token in ['MOB_ARCHETYPES', 'mobWaveSize', 'buildMobSwarm', 'mobAction', 'updateMobVisuals', 'hudMobs', 'mdReroll', 'rerollDraft', 'slice(0,3)', 'mdRoleFilters', 'mdClassFilter', 'mdSynergy', 'draftFilterRole', 'draftSynergyText', 'hudItems', 'ELITE_EVERY', 'BOSS_EVERY', 'MOB_TIERS', 'mobTierFor', 'isBoss', 'isElite', 'battleStatus', 'statusEnemies', 'statusFoeHeroes', 'statusMobs', 'statusHeroes', 'function updateBattleStatus']:
    if token not in src:
        problems.append('Mob-System fehlt: ' + token)
for token in ['battleKills', 'battleKillsValue', 'function updateBattleKills', 'killsTotal', 'G.battle.kills++']:
    if token not in src:
        problems.append('Besiegte-Gegner-Anzeige in der Kampfleiste fehlt: ' + token)
for token in ['heroAlert', 'heroAlertCount', 'function updateHeroAlert']:
    if token not in src:
        problems.append('Kritische-Helden-Warnung fehlt: ' + token)
for token in ['teamHpBar', 'teamHpFill', 'teamHpValue', 'teamHpPct', 'function updateTeamHpBar']:
    if token not in src:
        problems.append('Team-HP-Balken fehlt: ' + token)
for token in ['enemyHpBar', 'enemyHpFill', 'enemyHpPct', 'enemyHpValue', 'function updateEnemyHpBar', 'function shortHp', 'enemyhp b.abs', 'enemyhp.closing']:
    if token not in src:
        problems.append('Gegner-Stärkebalken fehlt: ' + token)
for token in ['NO_BATTLE_INTERVENTION = true', 'Automatischer Kampf', 'Eingriffe erst zwischen den Wellen', 'id="hudItems"']:
    if token not in src:
        problems.append('Automatischer Kampf ohne Eingriffe fehlt: ' + token)
for token in ['battleMana', 'manaBar', 'G.mana', 'btnHeal', 'btnNova', 'btnBattleHeal', 'btnBattleNova', 'btnItemHeal', 'btnPause', 'function useItem', 'function castFabelBlitz', 'function blitzTargets']:
    if token in src:
        problems.append('Mana oder aktiver Eingriff noch vorhanden: ' + token)
for token in ['id="btnBattleView"', 'function setCleanView',
              'document.getElementById("btnBattleView").onclick = toggleBattlePause;',
              'function setBattlePaused(on)', 'paused:false',
              'if(G.paused) return 0;', 'if(G.paused) return;',
              'body.clean-view .battle-bar',
              'function updateVisuals(time,dt,viewDt)', 'if(viewDt === undefined) viewDt = dt;',
              'cameraFocus.lerp(cameraDesired,Math.min(1,viewDt*2.4));',
              'updateVisuals(visualClock,visualDt,dt);', 'btnAtlasFromUnit',
              'const MOB_NUMBER_LIMIT = 18;', 'function showMobNumber(u)',
              '(!hasDamageFx(u) && !showMobNumber(u))']:
    if token not in src:
        problems.append('Pause/Kampfansicht/Schadenszahlen fehlt: ' + token)
for token in ['image-rendering:pixelated', 'filter:sepia(']:
    if token in src:
        problems.append('Kommandos-Filter noch vorhanden: ' + token)
for token in ['const CC0_TEXTURE_CACHE = {}', 'function cc0Texture(name,fallback,repeat)',
              'cc0Texture("stone_grass"', 'cc0Texture("stone_dirt"',
              'cc0Texture("water"', 'cc0Texture("circle_01"',
              'cc0Texture("brick_wall"', 'cc0Texture("roof_tiles"', 'cc0Texture("asphalt"']:
    if token not in src:
        problems.append('Prozedurale Textur-Verdrahtung fehlt: ' + token)
for token in ['textures/"+name+".png', 'new THREE.TextureLoader']:
    if token in src:
        problems.append('CC0-PNG-Ladung sollte entfernt sein: ' + token)
for rel in ['stone_grass.png', 'stone_dirt.png', 'brick_wall.png', 'roof_tiles.png',
            'asphalt.png', 'circle_01.png', 'flare_01.png', 'sand.png', 'water.png']:
    if (path.parent / 'textures' / rel).is_file():
        problems.append('CC0-Texturdatei sollte entfernt sein: textures/' + rel)
for token in ['battleGold', 'battleGoldValue', 'function updateBattleGold']:
    if token not in src:
        problems.append('Gold-Anzeige in der Kampfleiste fehlt: ' + token)
for token in ['id="battleGoldGain"', 'battleGoldGainUntil', 'battle-info.gold b.gain']:
    if token not in src:
        problems.append('Gold-Gewinn-Feedback in der Kampfleiste fehlt: ' + token)
for token in ['playerBossBar', 'playerBossBarFill', 'playerBossBarHp', 'playerBossBarPct', 'function updatePlayerBossBar']:
    if token not in src:
        problems.append('Eigener Boss-Lebensbalken fehlt: ' + token)
for token in ['bossBar', 'bossBarFill', 'bossBarHp', 'bossBarPct', 'function updateBossBar']:
    if token not in src:
        problems.append('Gegner-Boss-Lebensbalken fehlt: ' + token)
for token in ['id="btnZoomReset"', 'function resetCameraZoom', 'targetView = DEFAULT_VIEW;',
              'getElementById("btnZoomReset").onclick = resetCameraZoom;',
              'addEventListener("dblclick",resetCameraZoom)', 'if(e.key==="0") resetCameraZoom();']:
    if token not in src:
        problems.append('Zoom-Reset in der Kampfleiste fehlt: ' + token)
for token in ['const cameraPan = new THREE.Vector3(0,0,0);', 'let cameraFollow = true;',
              'function panCameraPixels', 'cameraPan.x = clamp(', 'cameraPan.z = clamp(',
              'touch-action:none', 'addEventListener("pointermove"']:
    if token not in src:
        problems.append('Freie Kamera-Bewegung (Pan) fehlt: ' + token)
for token in ['id="btnZoomReset" title="Kamera folgt dem Fokus – Ziehen schaltet auf frei">⌖ Folgen</button>',
              '.btn.ghost.camfree', 'function updateCameraButton', 'let cameraModeShown = null;',
              'b.textContent = cameraFollow ? "⌖ Folgen" : "⌖ Frei";',
              'b.classList.toggle("camfree",!cameraFollow);', 'updateCameraButton();']:
    if token not in src:
        problems.append('Kamera-Modus am Zoom-Button fehlt: ' + token)

for token in ['battleDudes', 'battleDudesValue', 'function updateBattleDudes', 'swarmStacks(sideUnits(G.battle,"player").length)']:
    if token not in src:
        problems.append('Duden-Bonus in der Kampfleiste fehlt: ' + token)
for token in ['function loseBattle', 'Niederlage in Welle', 'Gegner "+foesLeft+" übrig']:
    if token not in src:
        problems.append('Niederlage-Zusammenfassung fehlt: ' + token)
for token in ['function battleEndFx', 'spawnShockwave(u,color,1.25)', 'spawnBurst(u,burstColor,8,0.9)',
              'battleEndFx(G.team.filter(u => !u.isDead)', 'battleEndFx(fallen.length ? fallen : G.team']:
    if token not in src:
        problems.append('Sichtbares Kampfende-Feedback im 3D-Feld fehlt: ' + token)
for token in ['focusHp', 'focusName', 'focusHpValue', 'function updateFocusHp']:
    if token not in src:
        problems.append('Fokus-HP-Anzeige in der Kampfleiste fehlt: ' + token)
for token in ['focusAtkValue', 'Math.round(u.atk)']:
    if token not in src:
        problems.append('Fokus-Angriffsanzeige in der Kampfleiste fehlt: ' + token)
for token in ['focusStatus', 'function updateFocusHp', 'activeStatusKeys(u).map']:
    if token not in src:
        problems.append('Fokus-Statusanzeige in der Kampfleiste fehlt: ' + token)
for token in ['focusCd', 'focusCdValue', 'function updateFocusCooldown']:
    if token not in src:
        problems.append('Fokus-Zauber-Cooldown in der Kampfleiste fehlt: ' + token)
for token in ['id="focusMeta"', 'function updateFocusMeta']:
    if token not in src:
        problems.append('Fokus-Level/Rolle in der Kampfleiste fehlt: ' + token)
for token in ['focusTarget', 'focusTargetName', 'focusTargetMeta', 'focusTargetHp', 'focusTargetAtk', 'focusTargetStatus', 'function updateFocusTarget', 'activeStatusKeys(target).map']:
    if token not in src:
        problems.append('Fokus-Ziel in der Kampfleiste fehlt: ' + token)
for token in ['focusTargetCd', 'const targetSpell = SPELLS[target.spell]', 'const rest = Math.max(0,target.spellCd||0)', '"bereit"', 'cdEl.classList.toggle("ready",rest <= 0)', '.battle-info.focustarget .cd.ready']:
    if token not in src:
        problems.append('Zauber-Abklingzeit des Fokus-Ziels fehlt: ' + token)
for token in ['eliteInfo', 'statusElites', 'enemyMobs.filter(m => m.isElite)', 'battle-info.status .elites.show',
              'eliteInfoPlayer', 'statusElitesPlayer', 'playerMobs.filter(m => m.isElite)',
              'battle-info.status .elites.friendly']:
    if token not in src:
        problems.append('Eliten-Zähler im Kampfstatus fehlt: ' + token)
for token in ['function mobHitPulse', 'mobHitPulse(m)', 'hitFlash']:
    if token not in src:
        problems.append('Treffer-Impuls für Mobs fehlt: ' + token)
for token in ['function hasDamageFx', 'hasDamageFx(u)', 'u.isElite', 'u.isBoss']:
    if token not in src:
        problems.append('Treffer-Feedback für Elite-/Boss-Mobs fehlt: ' + token)
for token in ['function announceSpecialMobs', '  announceSpecialMobs();', 'pushEffect(m,m.isBoss ? "👑 Boss" : "✨ Elite",color)', 'if(specials.some(m => m.isBoss)) addShake(0.18)']:
    if token not in src:
        problems.append('Spawn-Ankündigung für Elite-/Boss-Mobs fehlt: ' + token)
for token in ['function hpBarRatio', 'hpShown:clamp(u.hp/u.maxHp,0,1)', 'group.userData.hpShown = ratio', 'const ratio = hpBarRatio(u,group,dt)']:
    if token not in src:
        problems.append('Weich animierter 3D-Lebensbalken fehlt: ' + token)
for token in ['spawnShockwave(u,"#4ade80",0.55)', 'spawnShockwave(u,"#8fb5ff",0.5)']:
    if token not in src:
        problems.append('Heil-/Schild-Ring im 3D-Feld fehlt: ' + token)
for token in ['function draftPickLevel', 'function draftPreviewStats', 'const previewLevel = draftPickLevel()', 'Lv ${previewLevel} · HP ${preview.hp} · ATK ${preview.atk}', 'const pickLevel = draftPickLevel()']:
    if token not in src:
        problems.append('Level-Vorschau im Draft fehlt: ' + token)
# Draft-Karten markieren Wesen, die eine noch fehlende Rolle schliessen.
for token in ['function draftGapLabel(role){', 'const gapLabel = draftGapLabel(unit.role);',
              'card.className = "cardpick"+(gapLabel ? " gap-fill-card" : "");',
              '<span class="gap-fill">', '.cardpick .gap-fill{', '.cardpick.gap-fill-card{',
              '✓ markiert Wesen, die eine fehlende Rolle füllen']:
    if token not in src:
        problems.append('Draft-Luecken-Markierung fehlt in index3d.html: ' + token)
if len(roster) != len(set(roster)):
    problems.append('doppelte Einheitenschlüssel')

for key, u in roster.items():
    for label in ['name', 'role', 'cls', 'ability', 'race']:
        if not u.get(label):
            problems.append(key + ': fehlt ' + label)
    if u.get('role') and u['role'] not in roles:
        problems.append(key + ': unbekannte Rolle ' + u['role'])
    for label in ['cls', 'cls2']:
        if u.get(label) and u[label] not in classes:
            problems.append(key + ': unbekannte Klasse ' + u[label])
    if u.get('race') and u['race'] not in races:
        problems.append(key + ': unbekannte Rasse ' + u['race'])
    if u.get('ability') and u['ability'] not in descs:
        problems.append(key + ': keine Fähigkeitenbeschreibung für ' + u['ability'])
    if u.get('ability') and u['ability'] not in innate:
        problems.append(key + ': keine INNATE-Definition für ' + u['ability'])
    spell = spell_override.get(key) or ability_spell.get(u.get('ability')) or (u.get('ability') if u.get('ability') in spells else 'schlag')
    if spell not in spells:
        problems.append(key + ': Zauber ' + spell + ' fehlt')

for key in spell_override:
    if key not in roster:
        problems.append('SPELL_OVERRIDE: unbekannte Einheit ' + key)
for value in spell_override.values():
    if value not in spells:
        problems.append('SPELL_OVERRIDE: unbekannter Zauber ' + value)
for value in ability_spell.values():
    if value not in spells:
        problems.append('ABILITY_SPELL: unbekannter Zauber ' + value)
for key in styles:
    if key not in roster:
        problems.append('MONSTER_STYLE: unbekannte Einheit ' + key)
for key, aura in traits.items():
    if key not in roster:
        problems.append('UNIT_TRAITS: unbekannte Einheit ' + key)
    if aura and aura not in auras:
        problems.append('UNIT_TRAITS: unbekannte Aura ' + aura)
for key, body in re.findall(r'([A-Za-z0-9_]+)\s*:\s*\{([^}]*)\}', extract_block('AURA_DEFS')):
    status = re.search(r'\bstatus\s*:\s*"([A-Za-z0-9_]+)"', body)
    if not status or status.group(1) not in statuses:
        problems.append('AURA_DEFS: ' + key + ' hat unbekannten Status ' + (status.group(1) if status else '?'))

# Kampffläche: eine durchgehende Fläche ohne Mittelstreifen oder Seitenfarben.
# moveUnit() clamping muss das komplette GRID erlauben, damit sich beide Seiten
# in der Mitte begegnen können (keine Trennung nach u.side).
for token in ['addGroundRect(0,0,0.22', 'addGroundRect(-2.9', 'addGroundRect(2.9', 'arenaPulse']:
    if token in src:
        problems.append('Trennlinie/seitliche Einfärbung in der Kampffläche vorhanden: ' + token)
for token in ['icon-item', 'Einstellungen</span>', 'Credits</span>',
              'treeTrunkMat', 'treeCrownMat', '{cityTree:true}']:
    if token not in src:
        problems.append('Menue-Labels oder Stadtbaeume fehlen: ' + token)
for token in ['function stoneTexture', 'cc0Texture("stone_dirt"', 'new THREE.BoxGeometry(part[2],0.18,part[3])', 'new THREE.PlaneGeometry(220,220)', 'cc0Texture("stone_grass",()=>stoneTexture(ARENA_BIOMES[0].base,true),48)']:
    if token not in src:
        problems.append('Steinboden (inkl. Vollbild-Flaeche) fehlt: ' + token)
for token in ['function moveToward', 'gx = clamp(gx,0,GRID.cols-1)', 'gy = clamp(gy,0,GRID.rows-1)']:
    if token not in src:
        problems.append('Freie Bewegung über das ganze Kampffeld fehlt: ' + token)
for token in ['function damageTextScale', 'damageTextScale(dmg,target,!!opts.crit)']:
    if token not in src:
        problems.append('Skalierte Trefferzahlen fehlen: ' + token)

# Japanische Stadtkulisse: Torii, Pagoden, Neon und Taxis sind reine Props.
for token in ['userData = {torii:true}', 'userData = {pagoda:true}',
              'userData = {kanaSign:true}', 'userData = {taxi:true}',
              'cc0Texture("roof_tiles",()=>null,1)']:
    if token not in src:
        problems.append('Japanische Stadt-Details fehlen: ' + token)

# Bigfoot-Prototyp des drehbaren Wesen-Atlasses: Sheet und Anbindung muessen
# im WebView-Build zusammen vorhanden sein (sonst bleibt die Zelle schwarz).
for token in ['id="atlasFrame"', 'background-image:url("creatures/bigfoot/turntable.png")',
              'background-size:400% 200%', 'function setAtlasFrame']:
    if token not in src:
        problems.append('Bigfoot-Turntable fehlt in index3d.html: ' + token)
if not (path.parent / 'creatures' / 'bigfoot' / 'turntable.png').is_file():
    problems.append('Bigfoot-Turntable-Datei fehlt im Assetordner')
# CC0-Atlas: alle drei Kernwesen haben ein lokales Turntable-Sheet.
for key in ['bigfoot', 'chupacabra', 'fee', 'godzilla', 'kingkong', 'mothra',
            'mechagodzilla', 'kingghidorah', 'rodan', 'shingodzilla',
            'burninggodzilla', 'minilla', 'gamera', 'anguirus', 'kumonga', 'destoroyah',
            'queenmuto', 'scarking', 'methuselah', 'warbat', 'shimo', 'godzillaearth',
            'bagan', 'oni', 'gyaos', 'vampire', 'werewolf', 'hydra',
            'hotzenplotz', 'ruebezahl', 'waldschrat', 'medusa', 'dschinn', 'kappa',
            'sukubus', 'lilith', 'goblin', 'alp', 'blaubart', 'hexe',
            'quetzalcoatl', 'ammit', 'tengu', 'yama', 'anansi', 'selkie',
            'nessie', 'mothman', 'jerseydevil', 'skinwalker', 'reineke', 'rotkaeppchen',
            'rumpelstilzchen', 'heinzelmaennchen', 'wichtigel', 'gartenelfe', 'lichtfee',
            'klabautermann', 'moosweiblein', 'aufhocker', 'fernrisswolf',
            'kroetenmoench', 'panzer', 'babajaga', 'mamiwata', 'nachtzerrer',
            'sensenmann', 'oma', 'opa', 'soldat', 'kampftruppe', 'feuerwehr',
            'hubschrauber', 'krankenwagen', 'drohne', 'schatten',
            'missionar', 'sanitaeter', 'rebelle', 'armee', 'bundeswehr', 'soeldner']:
    if not (path.parent / 'creatures' / key / 'turntable.png').is_file():
        problems.append('CC0-Turntable-Datei fehlt: ' + key)
    if 'creatures/'+key+'/turntable.png' not in src:
        problems.append('CC0-Turntable nicht angebunden: ' + key)
for token in ['chupacabra:{label:"Chupacabra"', 'fee:{label:"Fee"',
              'schatten:{label:"Schatten der Laterne"',
              'atlasFrame").style.backgroundImage']:
    if token not in src:
        problems.append('CC0-Atlas fuer Chupacabra/Fee fehlt: ' + token)

# Startbild wurde auf User-Wunsch entfernt: kein Overlay, kein Timer, kein Asset.
for token in ['splashOverlay', 'splash/start.png', 'splashLeft', 'splashEl']:
    if token in src:
        problems.append('Startbild-Rest sollte entfernt sein: ' + token)
if (path.parent / 'splash' / 'start.png').is_file():
    problems.append('Startbild-Datei splash/start.png sollte entfernt sein')

# Neuer Block: Boss-Brecher, vereinfachtes Menue und Laternen-Lichtkegel.
for token in ['Boss-Brecher ▼25 %', 'lampGlowMat', '{lampGlow:true}',
              'id="menuSettings" title="Einstellungen"', 'menu-actions .icon-btn']:
    if token not in src:
        problems.append('Boss-Brecher/Menue/Lampenlicht fehlt: ' + token)

# Block 8: Teamgroesse direkt im Menue, nasse Straßen als Kulisse.
for token in ['id="menuTeamSize"', 'function setMenuTeamSize',
              'menuSizeSel.onchange = () => setMenuTeamSize(menuSizeSel.value)',
              'puddleGlowMat', '{puddle:true}',
              'G.teamSize = clamp(G.teamSize,START_TEAM_MIN,TEAM_GROWTH_CAP)']:
    if token not in src:
        problems.append('Direkte Teamgroesse/Pfuetzen fehlen: ' + token)
if 'id="setTeamSize"' in src:
    problems.append('Teamgroesse sollte nicht mehr im Info-Dialog liegen')

# Nachkampf-Auswertung: Zaehlung und Panel muessen im WebView-Build zusammen liegen.
for token in ['id="battleReport"', 'id="battleReportTitle"', 'id="battleReportDamage"',
              'id="battleReportHeal"', 'id="battleReportTop"', 'id="btnReportClose"',
              'function noteBattleDamage', 'function noteBattleHeal', 'function battleReportData',
              'function showBattleReport', 'function hideBattleReport',
              'stats:{damage:{},heal:{}}', 'noteBattleDamage(source,target,dmg)',
              'noteBattleHeal(u,real)', 'showBattleReport(true)', 'showBattleReport(false)',
              'hideBattleReport();']:
    if token not in src:
        problems.append('Nachkampf-Auswertung fehlt in index3d.html: ' + token)

# Relikte nach Boss-Wellen: eigene Mechanik, keine Namen oder Grafiken der Referenz.
relic_start = src.find('const RELICS = [')
relic_block = src[relic_start:src.find('];',relic_start)] if relic_start >= 0 else ''
if relic_block.count('key:') != 5:
    problems.append('Relikte: erwartet 5, gefunden ' + str(relic_block.count('key:')))
for name in ['Wolfszahn','Eisenwurzel','Federmantel','Mondglas','Bernsteinherz']:
    if name not in relic_block:
        problems.append('Eigenes Relikt fehlt: ' + name)
for token in ['const RELIC_EVERY = BOSS_EVERY;', 'function relicForWave(wave)',
              'function grantRelicForWave(wave)', 'function relicBonuses()',
              'if(u.side !== "enemy"){', 'const rb = relicBonuses();',
              'G.lastRelic = r;', 'G.relics.push(r.key)',
              'G.relics = [];', 'G.lastRelic = null;',
              'const relic = grantRelicForWave(cleared);',
              ' Relikt "+relic.emoji+" "+relic.name',
              ' · Relikte "+G.relics.length']:
    if token not in src:
        problems.append('Relikt-Belohnung fehlt in index3d.html: ' + token)

# Visueller Hit-Stop: nur die Darstellung pausieren, die Simulation laeuft weiter.
for token in ['hitStop:0', 'const HIT_STOP_CRIT = 0.045', 'const HIT_STOP_KILL = 0.075',
              'const HIT_STOP_BOSS = 0.12', 'function triggerHitStop', 'function visualFrameDt',
              'if(SIM.headless || G.phase !== "battle" || !G.battle || !(seconds > 0)) return false;',
              'if(opts.crit && hasDamageFx(target)) triggerHitStop(HIT_STOP_CRIT);',
              'if(hasDamageFx(u)) triggerHitStop(u.isBoss ? HIT_STOP_BOSS : HIT_STOP_KILL);',
              'G.hitStop = 0;', 'const visualDt = visualFrameDt(dt)',
              'visualClock += visualDt', 'updateEffects(visualDt)',
              'updateVisuals(visualClock,visualDt,dt)']:
    if token not in src:
        problems.append('Visueller Hit-Stop fehlt in index3d.html: ' + token)

# Mechanik-Pivot bleibt; die CC0-Modelle/Texturen sind auf User-Wunsch entfernt.
assets = path.parent
for rel in ['vendor/GLTFLoader.js', 'vendor/SkeletonUtils.js',
            'models/universal_animation.glb', 'models/adventurer.glb']:
    if (assets / rel).is_file():
        problems.append('CC0-Modelldatei sollte entfernt sein: ' + rel)
for rel in ['adventurer.glb', 'astronaut.glb', 'beach.glb', 'business.glb',
            'casual.glb', 'farmer.glb', 'hoodie.glb', 'king.glb',
            'punk.glb', 'swat.glb', 'worker.glb']:
    if (assets / 'models' / 'modular' / rel).is_file():
        problems.append('CC0-Modularmodell sollte entfernt sein: models/modular/' + rel)
for token in ['models/universal_animation.glb', 'vendor/GLTFLoader.js',
              'vendor/SkeletonUtils.js', 'loadCc0ModelLibrary()',
              'CC0_MODEL_FILES', 'function cc0ClipMap']:
    if token in src:
        problems.append('CC0-Modell-Rest sollte entfernt sein: ' + token)
for token in ['function makeUniversalRig(){ return null; }',
              'function setUniversalClip(){ return; }', 'd.rig.mixer.update(dt)',
              'function castMechanic', 'function tickMechanics',
              'function speedSurge', 'function stormTrail',
              'stormHits[boss.id] = true', 'stormTrail(u,fromX,fromY,p.gx,p.gy,b)',
              'stormChainLogged = true', 'Kong-Kette!',
              'function evolutionStage', 'function evolutionColor',
              'function makeEvolutionRings', 'function makeEvolutionPips',
              'function updateEvolutionVisual', 'updateEvolutionVisual(u,group)',
              'function makeChargeBar', 'chargeBar.visible',
              'function mechanicEvolution', 'function statusIconTexture',
              'statusIcon.visible', '0xf472b6 : 0xc084fc',
              'id="abilityLog"', 'function logAbility', 'function renderAbilityLog',
              'abilityLog.push(', 'renderAbilityLog();',
              'mechanicChargeCap(u){ return 3; }',
              'SPELLS.atomstrahl.charge',
              'regrow:{label:"Nachwachsen"', 'Atomstrahl ', 'Sturm + Spott',
              'Kessel-Sprung!', 'Kind geraubt!', 'Ruf der Natur',
              'Feenkraft', 'Feenstaub', 'Waldgeflüster']:
    if token not in src:
        problems.append('Mechanik/Animation fehlt in index3d.html: ' + token)

if problems:
    for p in problems[:30]:
        print('FEHLER:', p)
    if len(problems) > 30:
        print('... und', len(problems) - 30, 'weitere')
    sys.exit(1)

print('Daten gültig: Einheiten', len(roster), 'Zauber', len(spells), 'Rollen', len(roles), 'Klassen', len(classes), 'Rassen', len(races))
