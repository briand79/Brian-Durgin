(function (root) {
  var DEFAULT_HTTP = "http://127.0.0.1:8755";
  var DEFAULT_WS = "ws://127.0.0.1:8755/ws";

  function joinUrl(base, path) {
    return String(base || "").replace(/\/+$/, "") + path;
  }

  function LiveBridgeClient(options) {
    options = options || {};
    this.httpBase = options.httpBase || DEFAULT_HTTP;
    this.wsUrl = options.wsUrl || DEFAULT_WS;
    this.socket = null;
    this.listeners = [];
    this.lastTelemetry = null;
  }

  LiveBridgeClient.prototype.onTelemetry = function (fn) {
    if (typeof fn === "function") this.listeners.push(fn);
    return this;
  };

  LiveBridgeClient.prototype.emit = function (frame) {
    this.lastTelemetry = frame;
    for (var i = 0; i < this.listeners.length; i++) this.listeners[i](frame);
  };

  LiveBridgeClient.prototype.connect = function () {
    var self = this;
    if (this.socket && (this.socket.readyState === 0 || this.socket.readyState === 1)) {
      return Promise.resolve(this.socket);
    }
    return new Promise(function (resolve, reject) {
      var ws = new WebSocket(self.wsUrl);
      self.socket = ws;
      ws.onopen = function () { resolve(ws); };
      ws.onerror = function () { reject(new Error("WebSocket connection failed")); };
      ws.onmessage = function (ev) {
        var data = ev.data;
        try { data = JSON.parse(ev.data); } catch (err) {}
        if (data && (data.type === "telemetry" || data.chip_id)) self.emit(data);
        if (self._wait) {
          var wait = self._wait;
          self._wait = null;
          wait(data);
        }
      };
    });
  };

  LiveBridgeClient.prototype.sendJson = function (obj) {
    var self = this;
    return this.connect().then(function () {
      return new Promise(function (resolve, reject) {
        self._wait = function (data) {
          if (data && data.type === "error") reject(new Error(data.error || "bridge error"));
          else if (data && data.type === "reply") resolve(data.result);
          else if (data && data.type === "result") resolve(data.result);
          else resolve(data);
        };
        self.socket.send(JSON.stringify(obj));
      });
    });
  };

  LiveBridgeClient.prototype.send = function (cmd) {
    var body = Object.assign({ op: "send" }, cmd || {});
    return this.sendJson(body);
  };

  LiveBridgeClient.prototype.allStop = function (cmd) {
    var body = Object.assign({ op: "all_stop", src: 30, dst: 250, all_stop: true, aead: true }, cmd || {});
    return this.sendJson(body);
  };

  LiveBridgeClient.prototype.http = function (method, path, body) {
    var opts = { method: method, headers: {} };
    if (body !== undefined) {
      opts.headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(body);
    }
    return fetch(joinUrl(this.httpBase, path), opts).then(function (resp) {
      return resp.json().then(function (data) {
        if (!resp.ok) throw new Error(data.error || ("HTTP " + resp.status));
        return data;
      });
    });
  };

  LiveBridgeClient.prototype.status = function () {
    return this.http("GET", "/api/status");
  };

  LiveBridgeClient.prototype.telemetry = function () {
    return this.http("GET", "/api/telemetry");
  };

  LiveBridgeClient.prototype.sendHttp = function (cmd) {
    return this.http("POST", "/api/send", cmd || {});
  };

  LiveBridgeClient.prototype.allStopHttp = function (cmd) {
    return this.http("POST", "/api/all-stop", cmd || {});
  };

  LiveBridgeClient.prototype.close = function () {
    if (this.socket) {
      try { this.socket.close(); } catch (err) {}
      this.socket = null;
    }
  };

  root.SolLatticeLiveBridgeClient = LiveBridgeClient;
  root.connectSolLatticeLiveBridge = function (options) {
    return new LiveBridgeClient(options);
  };
})(typeof window !== "undefined" ? window : globalThis);
