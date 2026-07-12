# Castle Infinity Analysis

## Application Overview
* **Game Identity:** The application is the client for **Castle Infinity**, a historically significant MMO for children from the late 1990s.
* **Technical Profile:** 
    * **Architecture:** 32-bit x86 Windows executable.
    * **Scale:** Approximately 6,095 functions and 29,302 symbols.
    * **Development Era:** Late 90s/Early 2000s, using **Miles Sound System (`MSS32.DLL`)** and **`WSOCK32.DLL`**.

## Functional Discoveries
* **Core Logic:** "C8" prefix (e.g., `CC8ClientDispatcher`, `CC8StreamDispatcher`) is shorthand for "Castle Infinity."
* **Login Pipeline:** `C8Client::LoginLoop` (`00401630`) manages connection state and credential validation.
* **Offline Mode:** Running with the `-n` flag triggers "Castle Infinity Unplugged," a local-only mode that disables server communication and makes the client authoritative over physics.

## Area Loading & Sector Management
* **Trigger Mechanism:** `CClientMsgService::SwitchToSector` (`004048d0`) initiates transitions via `C8Msg_SIP_ExitReq`.
* **Loading Workflow:**
    1. **Request:** Client calls `RequestSectorAddress` (`00402760`).
    2. **Execution:** `LoadSector` (`004591b0`) resolves paths via `ConstructSectorPath` (`00454350`) and loads `SYS\SECTORS\Sector%02d.p`.
* **Metadata Table:** Located at `00548ea0`, stores 16-byte entries for every area in the game.

## Verified Sector List (Complete 85 Sectors)
| ID | Name | Type | Notes / Context |
| :-- | :--- | :--- | :--- |
| 1 | Your Room | I | Starting instance. |
| 2 | Wading Pools | C | Early hub; "bacon shoes." |
| 3 | Control Room 1 | T | Team hub. |
| 4 | Water Whirled | T | "Don't wipe out!" |
| 5 | Seaquest 1 | T | Aquatic mission. |
| 6 | Danger Dive 1 | I | Vertical navigation. |
| 7 | Si! Cucumber | T | Air management. |
| 8 | Treasure Chest | I | Reward challenge. |
| 9 | Faucet Hall | C | "Drip by anytime!" |
| 10 | Monster Board | C | High scores. |
| 11 | Water Gun One | I | Shortcuts/Lifts. |
| 12 | Abyss 1 | I | Deep endgame challenges. |
| 13 | Abyss 2 | I | Deep endgame challenges. |
| 14 | Abyss 3 | I | Deep endgame challenges. |
| 15 | DownDownDown | I | "Something stinks." |
| 16 | Portrait Gallery | I | Character lore. |
| 17 | Super Duper Seaquest 1 | T | Advanced missions. |
| 18 | Super Duper Seaquest 2 | T | Advanced missions. |
| 19 | Super Duper Seaquest 3 | T | Advanced missions. |
| 20 | Water Gun Two | T | Encouraging team messages. |
| 21 | The Big Pit | I | Depth challenge. |
| 22 | Brainsucker Alley One | I | Recurring hazard. |
| 23 | Cheesy Chamber | C | Cheese product themes. |
| 24 | Double Secret Cheesy Chamber | I | Requires Monster Molar. |
| 25 | Hrozz's Hroost | C | Secret social area. |
| 26 | Chaos Corridor | I | "Missletoe required." |
| 27 | Hazard Hall | I | "Steer clear of the gears." |
| 28 | Hall of Noses | T | Requires cooperation. |
| 29 | Rungus Room | I | Home of Rungus the monster. |
| 30 | Deadend | I | "The bigger they fall." |
| 31 | Don't Go In Here | T | Forbidden entry zone. |
| 32 | Scram Knot 21 | T | Scramtrak station. |
| 33 | Scram Knot 27a | I | Scramtrak station. |
| 34 | Scram Center | T | Main transit hub. |
| 35 | Art-U-See 'Em | C | Art gallery. |
| 36 | Club Infinity | C | Major social hub. |
| 37 | Central Fountain | C | Heart of the Castle. |
| 38 | Doctor Foster's Lab | C | Quest initiation. |
| 39 | Poet's Loko | C | "Broken glass" theme. |
| 40 | Hall of Science | C | Educational area. |
| 41 | Beyond the Beyond 1 | C | Space/Low-G. |
| 42 | Beyond the Beyond 2 | C | Space/Low-G. |
| 43 | Control Room Two | T | Irving LePoe's domain. |
| 44 | God of the Sea | T | Irving LePoe's domain. |
| 45 | Le Grande Tracque | T | Racing sector. |
| 46 | Brainsucker Alley Two | I | Continued hazard path. |
| 47 | Hall of Peril | I | Salt themes. |
| 48 | Bridge of Death | I | Cooperation required. |
| 49 | Trace's Training Track | T | Training region. |
| 50 | Hall of Victory | T | Post-challenge area. |
| 51 | Sam 'n Gail | T | "The cable broke." |
| 52 | Hrozz's Landing | C | Landing bay. |
| 53 | Cloverleaf | C | Social junction. |
| 54 | Control Room 3 | T | Final control hub. |
| 56 | Oceana | T | Trish's domain. |
| 57 | Rodney's Obstacle Course | T | The R.O.C.K. |
| 58 | Trace's Training Sectors | T | Tutorial region. |
| 59 | Brainsucker Alley Part 4 | I | Final alley section. |
| 61 | Cake | C | "The cake is a lie." |
| 62 | Mayhem Manor | C | Stella's residence. |
| 66 | Vertigo | I | Greed/Verticality. |
| 67 | Trio Tyranny | T | Konami code reference. |
| 68 | Cheezowie | I | Rivalry/Challenge area. |
| 70 | Whole of Illusions | I | "Pipsqueaks" challenge. |
| 71 | Seismic Center | I | Reality-warping theme. |
| 77 | Theme | C | Entrance/Theme area. |
| 78 | StellaCenter | C | Stella's hub. |
| 80 | Corridor of Pain | I | Excavation danger. |
| 81 | Sands of Time | I | Endgame region. |
| 82 | World 1-1 | I | Mario tribute. |
| 83 | Designer's Den | I | Physics test lab. |
| 85 | Architects' Attic | I | Secret dev area (Michael Casadevall). |

## Sector Map & Connectivity
The Castle is organized around a central hub and a transit system.

### **1. Central Hub (Sector 37)**
The **Central Fountain** links to:
* **Sector 2:** Wading Pools (Early hub)
* **Sector 26:** Chaos Corridor (Challenge entry)
* **Sector 35:** Art-U-See 'Em (Gallery)
* **Sector 36:** Club Infinity (Social)
* **Sector 40:** Hall of Science (Educational)

### **2. Scramtrak Transit (Sector 34)**
The **Scram Center** station links to distant "Knots":
* **Sector 32:** Scram Knot 21
* **Sector 33:** Scram Knot 27a

### **3. The Aquatic Chain**
* **Chain:** Wading Pools (2) -> Water Whirled (4) -> Sea Quest (5/17) -> Danger Dive (6/8).
* **Shortcuts:** Water Gun One (11) provides high-speed transit back to the Wading Pools or Central Fountain.

### **Sector Connectivity Graph**
```json
{
  "hub": "Central Fountain (37)",
  "nodes": [
    {"id": 1, "name": "Your Room", "type": "Instance"},
    {"id": 2, "name": "Wading Pools", "type": "Common"},
    {"id": 11, "name": "Water Gun One", "type": "Instance"},
    {"id": 26, "name": "Chaos Corridor", "type": "Instance"},
    {"id": 34, "name": "Scram Center", "type": "Team"},
    {"id": 37, "name": "Central Fountain", "type": "Common"},
    {"id": 40, "name": "Hall of Science", "type": "Common"}
  ],
  "edges": [
    {"from": 37, "to": 2, "label": "Main Entrance"},
    {"from": 37, "to": 26, "label": "To Challenge Region"},
    {"from": 37, "to": 40, "label": "To Educational Region"},
    {"from": 11, "to": 2, "label": "Nifty Lift"},
    {"from": 11, "to": 37, "label": "Nifty Lift"},
    {"from": 2, "to": 4, "label": "Aquatic Chain Part 1"},
    {"from": 4, "to": 5, "label": "Aquatic Chain Part 2"},
    {"from": 5, "to": 8, "label": "To Danger Dive"},
    {"from": 26, "to": 27, "label": "To Hazard Hall"},
    {"from": 27, "to": 28, "label": "To Hall of Noses"},
    {"from": 12, "to": 13, "label": "Abyss Progression"},
    {"from": 13, "to": 14, "label": "Abyss Progression"},
    {"from": 14, "to": 15, "label": "To DownDownDown"},
    {"from": 34, "to": 32, "label": "Scramtrak Line 21"},
    {"from": 34, "to": 33, "label": "Scramtrak Line 27a"}
  ]
}
```

## Character Movement & Physics
The game uses a tiered input-to-physics pipeline:
1. **Input Layer (`C8Input::GetStandardizedInput` - `00458170`):** Polls joystick (`C8Input::PollJoystick` - `004977f0`) and keyboard, translating them into standardized bitflags.
2. **Brain Layer (`C8Input::DispatchBrainMessages` - `004642d0`):** Dispatches high-level messages (`LBTN`, `RBTN`, `ABTN`) to the object's "Brain" (controller script).
3. **Physics Engine (`C8Physics::Integrate` - `0043f500`):** Performs per-tick integration of `Origin`, `Velocity`, and `Accel`. Orchestrated by `C8Object::UpdatePhysicsAndBrain` (`004372e0`).
   * **Dampening:** Automatically reduces velocity over time (`V = V - V/6`) to simulate friction.
   * **Authority:** In offline mode (`-n`), the client has full authority over physics, allowing for stable coordinate and velocity manipulation (e.g., flight or wall-clipping).

## Player Statistics & "Saving"
Since there is no local save-file logic, offline progress must be managed via memory manipulation:
* **Stat Structure:** Stats are held in a volatile structure managed by the client dispatcher.
* **Workaround:** To "save" progress, users must use a memory editor (like Cheat Engine) to record the addresses of their stats and manually re-apply (write) those values in future sessions.
* **Tracked Stats:** Gludge, Score, Schtick Parts, and Inventory (CItem list).

## SCHTICK Figure Parts (Art Asset Verified)
The game uses a modular part system defined in `SYS\SCHTICK\SCHTICK.P`. Parts are categorized by `H` (Head), `T` (Torso), and `L` (Legs).

### **Core Part Locations & Acquisition**
| Set Name | Theme | Primary Level(s) | Notes |
| :--- | :--- | :--- | :--- |
| **Rodney** | Default Hero | Rodney's Obstacle Course (57) | Early game / Challenge reward. |
| **Stella** | Manor/Mystery | Mayhem Manor (62) | Found in "Stella's Hub" chests. |
| **Rungus** | Monster | The Rungus Room (29) | High score reward (Monster Board). |
| **Hrozz** | Monster Chef | Hrozz's Hroost (25) | Secret area "Goodie" collection. |
| **Brainsucker**| Alien | Brainsucker Alleys (22, 46, 59)| Challenge clearance reward. |
| **Dr. Foster** | Science | Hall of Science (40) | Educational quest reward. |
| **Architect** | Developer | Architects' Attic (85) | Secret area exploration. |
| **Hammer/Periscope**| Quirky | Hall of Noses (28) | Specialized challenge rewards (e.g., L29BLOCK, T21HEROINE). |
| **Toilet/Skillet**| Humorous | Art U See 'Em (35) | Social/Gallery interaction. |

### **Asset IDs (Sample)**
* **Heads (H):** H01BALLOON, H02HAMMER, H03WEDGE, H04FISHBOWL, H08TEETH, H11PERISCOPE, H12ROBOT, H19TV, H31VOLCANO, H37PUMPHEAD, H40PUMPKIN, H50ARCHITECT, H51TOILET.
* **Torsos (T):** T01SPRING, T02SAFE, T10LIGHTBULB, T15TENTACLE, T21HEROINE, T27BARBERPOLE, T32CAKE, T56SUBMARINE.
* **Legs (L):** L02SUCTIONCUPS, L06UNICYCLE, L12YETI, L18TURTLESKATE, L24ROCKET, L29BLOCK, L53BUZZSAW, L54RUNGUS.

## Technical Architecture (Renamed Functions)
| Address | New Name | Original/Description |
| :--- | :--- | :--- |
| `00407540` | `WinMain` | Entry Point. |
| `00456e10` | `CMyApp::InitializeEngine` | Main initialization. |
| `00401630` | `C8Client::LoginLoop` | Networking & credentials. |
| `004591b0` | `LoadSector` | Main area loader. |
| `00454350` | `ConstructSectorPath` | Path utility for `.p` and `.obj` files. |
| `00453fa0` | `ResolveSystemPath` | Resource path resolver. |
| `004977f0` | `C8Input::PollJoystick` | `joyGetPosEx` interface. |
| `00458170` | `C8Input::GetStandardizedInput` | Unified keyboard/joystick handler. |
| `004642d0` | `C8Input::DispatchBrainMessages` | Input to game-logic translator. |
| `004372e0` | `C8Object::UpdatePhysicsAndBrain` | Main object update orchestrator. |
| `0043f500` | `C8Physics::Integrate` | Physics math (Pos += Vel). |
| `0043f4a0` | `C8Physics::SerializeAttributes` | Mass and limit serialization. |
| `0044b460` | `C8Script::SetPhyVel` | Script interface to physics. |
| `0044ed30` | `CEvtInputManager::CEvtInputManager` | Input system constructor. |
| `004048d0` | `CClientMsgService::SwitchToSector` | Transition initiator. |
| `00402760` | `RequestSectorAddress` | Network request for area data. |
| `00460700` | `CSchtickView::CSchtickView` | Schtick figure part handler. |
