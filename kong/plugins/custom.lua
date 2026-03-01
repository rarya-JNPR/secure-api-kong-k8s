local _M = {}

function _M.access()
  local req_id = kong.request.get_header("X-Request-Id")
  if not req_id then
    req_id = kong.request.get_header("X-Correlation-Id")
  end
  if not req_id then
    req_id = tostring(kong.request.get_id())
    kong.service.request.set_header("X-Request-Id", req_id)
  end

  kong.response.set_header("X-Trace-Id", req_id)
  kong.log.info("request_id=", req_id, " path=", kong.request.get_path())
end

return _M
