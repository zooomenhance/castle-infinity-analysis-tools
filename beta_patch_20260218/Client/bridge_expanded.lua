-- ============================================================================
-- CHEATENGINE MCP BRIDGE v12.2.3 (Final Polish Edition)
-- ============================================================================
if _G.mcp_bridge_running then 
    _G.mcp_bridge_running = false
    sleep(200) 
end
_G.mcp_bridge_running = true

local PIPE_NAME = "CE_MCP_Bridge_v101"
local VERSION = "12.2.3"

-- ============================================================================
-- JSON LIBRARY (Reliable)
-- ============================================================================
local json = {}
local function decode_scanwhite(str, pos) return str:find("%S", pos) or #str + 1 end
local function decode_string(str, pos)
  local startpos = pos + 1; local endpos = pos
  while true do
    endpos = str:find('["\\]', endpos + 1)
    if not endpos then return nil, "expected closing quote" end
    if str:sub(endpos, endpos) == '"' then break end
    endpos = endpos + 1
  end
  return str:sub(startpos, endpos - 1), endpos + 1
end
local function decode_number(str, pos)
  local numstr = str:match("^-?%d+%.?%d*[eE]?[+-]?%d*", pos)
  return tonumber(numstr), pos + #numstr
end
local function decode_array(str, pos)
  pos = pos + 1; local arr = {}; pos = decode_scanwhite(str, pos)
  if str:sub(pos, pos) == "]" then return arr, pos + 1 end
  while true do
    local val; val, pos = json.decode(str, pos)
    table.insert(arr, val); pos = decode_scanwhite(str, pos)
    local c = str:sub(pos, pos)
    if c == "]" then return arr, pos + 1 end
    if c ~= "," then return nil, "expected ','" end
    pos = decode_scanwhite(str, pos + 1)
  end
end
local function decode_object(str, pos)
  pos = pos + 1; local obj = {}; pos = decode_scanwhite(str, pos)
  if str:sub(pos, pos) == "}" then return obj, pos + 1 end
  while true do
    local key, val; key, pos = decode_string(str, pos)
    pos = decode_scanwhite(str, pos); pos = pos + 1 -- skip ':'
    val, pos = json.decode(str, pos); obj[key] = val; pos = decode_scanwhite(str, pos)
    local c = str:sub(pos, pos)
    if c == "}" then return obj, pos + 1 end
    if c ~= "," then return nil, "expected ','" end
    pos = decode_scanwhite(str, pos + 1)
  end
end
function json.decode(str, pos)
  pos = pos or 1; pos = decode_scanwhite(str, pos); local c = str:sub(pos, pos)
  if c == '"' then return decode_string(str, pos) end
  if c == '{' then return decode_object(str, pos) end
  if c == '[' then return decode_array(str, pos) end
  if c:match("[%d-]") then return decode_number(str, pos) end
  if str:sub(pos, pos+3) == "true" then return true, pos + 4 end
  if str:sub(pos, pos+4) == "false" then return false, pos + 5 end
  if str:sub(pos, pos+3) == "null" then return nil, pos + 4 end
  return nil, "invalid char"
end
function json.encode(v)
  if v == nil then return "null" end
  local t = type(v)
  if t == "string" then return '"' .. v .. '"' end
  if t == "number" or t == "boolean" then return tostring(v) end
  if t == "table" then
    local is_arr = #v > 0 or (next(v) == nil)
    local res = is_arr and "[" or "{"; local first = true
    for k, val in pairs(v) do
      if not first then res = res .. "," end
      if is_arr then res = res .. json.encode(val)
      else res = res .. '"' .. k .. '":' .. json.encode(val) end
      first = false
    end
    return res .. (is_arr and "]" or "}")
  end
  return "null"
end

-- ============================================================================
-- HANDLERS
-- ============================================================================
local Handlers = {}
function Handlers.ping(p) return { success = true, version = VERSION, message = "Bridge v12.2.3 Alive" } end
function Handlers.read_memory(p)
    local addr = getAddressSafe(p.address); if not addr then return {success=false, error="bad addr"} end
    local bytes = readBytes(addr, p.size or 256, true); if not bytes then return {success=false, error="read fail"} end
    return { success = true, bytes = bytes }
end
function Handlers.write_integer(p)
    local addr = getAddressSafe(p.address); if not addr then return {success=false} end
    return { success = writeInteger(addr, p.value) }
end
function Handlers.aob_scan(p)
    local ms = createMemScan()
    ms.firstScan(soExactValue, vtByteArray, nil, p.pattern, "", 0, 0x7FFFFFFFFFFF, "+X", fsmNotAligned, "1", true, false, false, false)
    ms.waitTillDone()
    local fl = createFoundList(ms); fl.initialize()
    local res = {}; for i=0, math.min(fl.Count, 50)-1 do table.insert(res, fl.getAddress(i)) end
    fl.destroy(); ms.destroy()
    return { success = true, results = res }
end

-- ============================================================================
-- SERVER
-- ============================================================================
local function execute(jsonReq)
    local req = json.decode(jsonReq)
    if not req or not req.method then return '{"error":"parse"}' end
    local h = Handlers[req.method]; if not h then return '{"error":"no handler"}' end
    local ok, res = pcall(h, req.params)
    return json.encode({ result = res, id = req.id })
end

function PipeWorker()
    local s = createPipe(PIPE_NAME, 1024*1024, 1024*1024, 1)
    if not s or not s.valid then print("Error: Pipe Busy") return end
    print("Bridge v" .. VERSION .. " ACTIVE")
    while _G.mcp_bridge_running do
        s.acceptConnection()
        if s.Connected then
            local len = s.readDword()
            if len and len > 0 then
                local resp = execute(s.readString(len))
                s.writeDword(#resp); s.writeString(resp)
            end
        end
        sleep(10)
    end
    s.destroy()
end
createThread(PipeWorker)
