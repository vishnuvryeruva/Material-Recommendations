sap.ui.define([
  "sap/ui/core/UIComponent",
  "sap/ui/model/json/JSONModel"
], function (UIComponent, JSONModel) {
  "use strict";

  return UIComponent.extend("mygo.materialreco.Component", {
    metadata: {
      manifest: "json"
    },

    init: function () {
      UIComponent.prototype.init.apply(this, arguments);

      this.setModel(new JSONModel({
        busy: false,
        rptEnabled: false,
        useRpt: false,
        minConfidence: 0.35,
        query: "",
        sampleQueries: [],
        engine: "",
        note: "",
        attributes: [],
        materials: [],
        hasResults: false
      }), "app");
    }
  });
});
