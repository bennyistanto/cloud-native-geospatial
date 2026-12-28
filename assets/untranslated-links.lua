--[[
Links to a chapter that is not translated yet, run on every page at render time.

A chapter links to its neighbours by file name: [Chapter 7](07-tuning-cogs.ipynb). While that chapter does
not exist in the page's language, tools/prepare.py writes a placeholder page for it, <lang>/untranslated/<name>.qmd,
which offers the other language. This filter points such a link at the placeholder. When the translation arrives,
the link in the chapter is right as it stands and nothing has to be changed.
]]

local function exists(path)
  local f = io.open(path, "r")
  if f then f:close() return true end
  return false
end

function Link(el)
  local name, ext, rest = el.target:match("^(%d%d%-[%w%-]+)(%.%a+)(#?.*)$")
  if not name or (ext ~= ".ipynb" and ext ~= ".qmd") then return nil end
  local here = pandoc.path.directory(quarto.doc.input_file)
  if exists(pandoc.path.join({here, name .. ".ipynb"})) or exists(pandoc.path.join({here, name .. ".qmd"})) then
    return nil
  end
  if exists(pandoc.path.join({here, "untranslated", name .. ".qmd"})) then
    el.target = "untranslated/" .. name .. ".qmd"
    return el
  end
end
