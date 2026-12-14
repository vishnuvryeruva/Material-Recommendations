sap.ui.define([
  "sap/ui/core/mvc/Controller",
  "sap/m/MessageBox",
  "sap/m/MessageToast",
  "sap/ui/core/BusyIndicator"
], function (Controller, MessageBox, MessageToast, BusyIndicator) {
  "use strict";

  return Controller.extend("mygo.materialreco.controller.App", {
    onInit: function () {
      this._loadHealth();
      this._loadSamples();
    },

    _model: function () {
      return this.getOwnerComponent().getModel("app");
    },

    _loadHealth: function () {
      var oModel = this._model();
      fetch("/api/health")
        .then(function (r) { return r.json(); })
        .then(function (h) {
          oModel.setProperty("/rptEnabled", !!h.rpt_enabled);
          oModel.setProperty("/useRpt", !!h.rpt_enabled);
          oModel.setProperty("/minConfidence", h.min_confidence);
        })
        .catch(function () {
          oModel.setProperty("/rptEnabled", false);
        });
    },

    _loadSamples: function () {
      var oModel = this._model();
      fetch("/api/samples")
        .then(function (r) { return r.json(); })
        .then(function (data) {
          var queries = (data.queries || []).slice(0, 8).map(function (q) {
            return { text: q };
          });
          oModel.setProperty("/sampleQueries", queries);
        })
        .catch(function () {
          oModel.setProperty("/sampleQueries", []);
        });
    },

    onSamplePress: function (oEvent) {
      var sText = oEvent.getSource().getText();
      this._model().setProperty("/query", sText);
    },

    onClear: function () {
      var oModel = this._model();
      oModel.setProperty("/query", "");
      oModel.setProperty("/hasResults", false);
      oModel.setProperty("/note", "");
      oModel.setProperty("/attributes", []);
      oModel.setProperty("/materials", []);
      oModel.setProperty("/engine", "");
    },

    onRecommend: function () {
      var oModel = this._model();
      var sQuery = (oModel.getProperty("/query") || "").trim();
      if (!sQuery) {
        MessageToast.show("Enter a material description");
        return;
      }

      oModel.setProperty("/busy", true);
      BusyIndicator.show(0);

      var that = this;
      fetch("/api/recommend", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: sQuery,
          use_rpt: !!oModel.getProperty("/useRpt")
        })
      })
        .then(function (r) {
          return r.json().then(function (data) {
            if (!r.ok) {
              throw new Error(data.detail || "Request failed");
            }
            return data;
          });
        })
        .then(function (data) {
          that._applyResult(data);
        })
        .catch(function (err) {
          MessageBox.error(err.message || String(err));
          oModel.setProperty("/hasResults", false);
        })
        .finally(function () {
          oModel.setProperty("/busy", false);
          BusyIndicator.hide();
        });
    },

    _applyResult: function (data) {
      var oModel = this._model();
      var preds = data.predictions || {};
      var order = [
        { key: "material_type", label: "Material Type" },
        { key: "material_group", label: "Material Group" },
        { key: "uom", label: "Base Unit of Measure" }
      ];

      var attributes = order.map(function (item) {
        var p = preds[item.key] || {};
        return {
          key: item.key,
          label: p.label || item.label,
          value: p.value || "—",
          group_name: p.group_name && p.group_name !== p.value ? p.group_name : "",
          confidence: p.confidence,
          valid: !!p.valid
        };
      });

      var note = data.note || "";
      if (data.rpt_error) {
        note = (note ? note + " " : "") + "RPT fallback: " + data.rpt_error;
      }

      oModel.setProperty("/engine", data.engine || "");
      oModel.setProperty("/note", note);
      oModel.setProperty("/attributes", attributes);
      oModel.setProperty("/materials", data.valid_materials || []);
      oModel.setProperty("/hasResults", true);
    },

    onPushMdg: function () {
      var oTable = this.byId("materialsTable");
      var aContexts = oTable.getSelectedContexts("app") || [];
      var aMats = aContexts.map(function (ctx) {
        return ctx.getProperty("material");
      });

      if (!aMats.length) {
        MessageToast.show("Select one or more materials first");
        return;
      }

      MessageBox.information(
        "PoC stub: would create an MDG change request for:\n\n" + aMats.join("\n"),
        { title: "Push to MDG" }
      );
    }
  });
});
