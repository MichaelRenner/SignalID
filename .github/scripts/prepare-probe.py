from pathlib import Path
import sys, shutil
p = sys.argv[1]
assert p in "FGHIJKLM" and len(p)==1
app = Path("SignalID - App/app")
src = app / "src/main/java"
pkg = src / "com/tortillum/signalid"
gradle = app / "build.gradle"
g = gradle.read_text()
g = g.replace("versionName '2.1.0'", "versionName '2.1.0-probe-"+p+"'")
if p not in "KL":
    package = "de.dd0ul.signalid" if p == "M" else "com.tortillum.signalid.probe"+p.lower()
    g = g.replace("applicationId 'com.tortillum.signalid'", "applicationId '"+package+"'")
manifest = app / "src/main/AndroidManifest.xml"
m = manifest.read_text().replace('@string/app_name', 'SignalID Probe '+p)
if p in "FGH":
    original = pkg / "MainActivity.java"
    keep = {}
    if p == "H":
        for name in ("RecordManager.java", "ExtAudioRecorder.java"):
            keep[name] = (pkg/name).read_text()
    shutil.rmtree(src)
    pkg.mkdir(parents=True)
    for name, body in keep.items():
        (pkg/name).write_text(body)
    m = m.replace('<activity android:name=".PlusActivity" android:exported="false"></activity>', '')
    if p in "FG":
        m = m.replace('<uses-permission android:name="android.permission.RECORD_AUDIO" />','')
    if p == "F":
        g = g.replace(" implementation 'com.github.wendykierp:JTransforms:3.1'", "")
    if p == "G":
        g = g.replace("com.github.wendykierp:JTransforms:3.1", "org.apache.commons:commons-math3:3.5")
    extra = ""
    if p == "G":
        extra = 'info.append(" Math: " + new org.apache.commons.math3.stat.descriptive.DescriptiveStatistics(new double[]{1,2,3}).getMean());'
    if p == "H":
        extra = 'double[] a = {1,2,3,4}; new org.jtransforms.fft.DoubleFFT_1D(4).realForward(a); info.append(" FFT OK"); findViewById(R.id.main_imageButtonSearch).setOnClickListener(v -> { if(checkSelfPermission(android.Manifest.permission.RECORD_AUDIO)!=0) { requestPermissions(new String[]{android.Manifest.permission.RECORD_AUDIO},1); return; } if(rec==null) { rec=new RecordManager(new java.io.File(getCacheDir(),"probe.wav").getPath()); rec.start(); info.setText("Recording - tap to stop"); } else { rec.stop(); rec=null; info.setText("Recording stopped"); }});'
    field = "RecordManager rec;" if p == "H" else ""
    original.write_text("""package com.tortillum.signalid;
public class MainActivity extends androidx.appcompat.app.AppCompatActivity {
""" + field + """
@Override public void onCreate(android.os.Bundle b) {
super.onCreate(b);
setContentView(R.layout.activity_main);
if(getSupportActionBar()!=null) getSupportActionBar().hide();
android.widget.TextView info=findViewById(R.id.main_textViewInfo);
info.setText("Probe """+p+"""");
""" + extra + """
}
}
""")
    # Remove recognition model assets from early probes.
    assets = app / "src/main/assets"
    if assets.exists(): shutil.rmtree(assets)
if p in "JLM":
    # Diagnostic release signed with the CI debug key, not a production key.
    g = g.replace(" compileOptions", " buildTypes { release { signingConfig signingConfigs.debug; minifyEnabled false } }\n compileOptions")
gradle.write_text(g)
import xml.etree.ElementTree as ET
root = ET.fromstring(m)
ns = "{http://schemas.android.com/apk/res/android}"
launchers = [a for a in root.findall(".//activity") + root.findall(".//activity-alias") if any(c.get(ns+"name") == "android.intent.category.LAUNCHER" for c in a.findall("./intent-filter/category"))]
assert len(launchers) == 1, "Expected exactly one launcher activity"
manifest.write_text(m.replace("SignalID Probe "+p, "Probe "+p))
