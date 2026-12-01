// ES3 ExtendScript: Safely audit any After Effects .aep via backup copy (`AfterFX.exe -m -noui -r`)
// Edit AEP_SRC, AEP_BAK, and LOG_OUT before invoking headless with -m flag.
app.beginSuppressDialogs();
var AEP_SRC = "C:/path/to/Project.aep";
var AEP_BAK = "C:/path/to/Project_user_backup.aep";
var LOG_OUT = "C:/path/to/user_aep_audit.txt";

var log = new File(LOG_OUT);
log.encoding = "UTF-8";
log.open("w");
try {
    var srcFile = new File(AEP_SRC);
    var bakFile = new File(AEP_BAK);
    srcFile.copy(bakFile);
    app.open(bakFile);
    log.writeln("OPENED_BACKUP bytes=" + bakFile.length + " numItems=" + app.project.numItems + " rqItems=" + app.project.renderQueue.numItems);
    for (var it = 1; it <= app.project.numItems; it++) {
        var item = app.project.item(it);
        if (item instanceof CompItem) {
            log.writeln("=== COMP: " + item.name + " w=" + item.width + " h=" + item.height + " fps=" + item.frameRate + " dur=" + item.duration + " layers=" + item.numLayers + " ===");
            for (var li = 1; li <= item.numLayers; li++) {
                try {
                    var lyr = item.layer(li);
                    var srcName = (lyr.source && lyr.source.file) ? lyr.source.file.name : (lyr.source ? lyr.source.name : "solid/null");
                    var scStr = "", posStr = "", opStr = "";
                    try {
                        var tr = lyr.property("ADBE Transform Group");
                        if (tr) {
                            var pSc = tr.property("ADBE Scale");
                            var pPo = tr.property("ADBE Position");
                            var pOp = tr.property("ADBE Opacity");
                            if (pSc) scStr = pSc.numKeys ? ("k" + pSc.numKeys + ":[" + Number(pSc.keyValue(1)[0]).toFixed(1) + "->" + Number(pSc.keyValue(pSc.numKeys)[0]).toFixed(1) + "]") : ("[" + Number(pSc.value[0]).toFixed(1) + "," + Number(pSc.value[1]).toFixed(1) + "]");
                            if (pPo) posStr = pPo.numKeys ? ("k" + pPo.numKeys + ":[" + Number(pPo.keyValue(1)[0]).toFixed(0) + "->" + Number(pPo.keyValue(pPo.numKeys)[0]).toFixed(0) + "]") : ("[" + Number(pPo.value[0]).toFixed(0) + "," + Number(pPo.value[1]).toFixed(0) + "]");
                            if (pOp) opStr = pOp.numKeys ? ("k" + pOp.numKeys + ":" + Number(pOp.keyValue(1)).toFixed(0) + "->" + Number(pOp.keyValue(pOp.numKeys)).toFixed(0)) : (Number(pOp.value).toFixed(0));
                        }
                    } catch (te) {}
                    var trStr = "";
                    try {
                        if (lyr.timeRemapEnabled) {
                            var rem = lyr.property("ADBE Time Remapping");
                            var ks = [];
                            for (var k = 1; k <= Math.min(4, rem.numKeys); k++) ks.push(rem.keyTime(k).toFixed(2) + "->" + rem.keyValue(k).toFixed(2));
                            trStr = " TR[" + ks.join(",") + "]";
                        }
                    } catch (re) {}
                    var maskCount = 0;
                    try {
                        var mp = lyr.property("ADBE Mask Parade");
                        if (mp) maskCount = mp.numProperties;
                    } catch (me) {}
                    var audStr = "";
                    try {
                        var ag = lyr.property("ADBE Audio Group");
                        if (ag && lyr.hasAudio) {
                            var lvl = ag.property("ADBE Audio Levels");
                            if (lvl) audStr = " audEn=" + lyr.audioEnabled + (lvl.numKeys ? (" audK=" + lvl.numKeys) : (" aud=[" + Number(lvl.value[0]).toFixed(1) + "]"));
                        }
                    } catch (ae) {}
                    var effStr = [];
                    var ep = lyr.property("ADBE Effect Parade");
                    if (ep) {
                        for (var ei = 1; ei <= ep.numProperties; ei++) {
                            var ef = ep.property(ei);
                            if (ef.matchName === "ADBE Lumetri" || ef.matchName === "ADBE Color Balance 2") {
                                var vals = [];
                                for (var pi = 1; pi <= ef.numProperties; pi++) {
                                    try {
                                        var pr = ef.property(pi);
                                        if (pr && pr.propertyValueType === PropertyValueType.OneD && pr.isModified) {
                                            vals.push(pr.name + "=" + Number(pr.value).toFixed(2));
                                        }
                                    } catch (pe) {}
                                }
                                effStr.push(ef.name + "(" + vals.join(", ") + ")");
                            } else {
                                effStr.push(ef.name + "[" + ef.matchName + (ef.enabled ? "" : ":DISABLED") + "]");
                            }
                        }
                    }
                    log.writeln(li + ". en=" + lyr.enabled + " " + lyr.name + " | src=" + srcName + " | in=" + lyr.inPoint.toFixed(2) + " out=" + lyr.outPoint.toFixed(2) + " st=" + lyr.startTime.toFixed(2) + " sc=" + scStr + " pos=" + posStr + " op=" + opStr + " masks=" + maskCount + trStr + audStr + " | fx=" + effStr.join("; "));
                } catch (le) {
                    log.writeln(li + ". LAYER_ERR=" + le.toString());
                }
            }
        }
    }
} catch (err) {
    log.writeln("ERR: " + err.toString() + " line=" + err.line);
}
log.close();
app.endSuppressDialogs(false);
app.quit();
