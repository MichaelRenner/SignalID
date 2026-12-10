import pathlib, shutil, sys
stage=sys.argv[1]
src=pathlib.Path('SignalID - App/app/src/main')
dst=pathlib.Path('security-probe/app/src/main')
if dst.exists(): shutil.rmtree(dst)
dst.mkdir(parents=True)
java=dst/'java/com/tortillum/signalid'
java.mkdir(parents=True)
if stage=='E':
    shutil.copytree(src,dst,dirs_exist_ok=True)
    p=dst/'AndroidManifest.xml'
    p.write_text(p.read_text().replace('package="com.tortillum.signalid"',''))
else:
    if stage!='A':
        shutil.copytree(src/'res',dst/'res')
    if stage=='D':
        for name in ['RecordManager.java','ExtAudioRecorder.java']:
            shutil.copy2(src/'java/com/tortillum/signalid'/name,java/name)
        for name in ['wavReader','wavsplitter']:
            source=src/'java/com/tortillum/salome'/name
            shutil.copytree(source,dst/'java/com/tortillum/salome'/name)
    permission='<uses-permission android:name="android.permission.RECORD_AUDIO"/>' if stage=='D' else ''
    theme='@style/AppTheme' if stage!='A' else '@android:style/Theme.Material.Light'
    (dst/'AndroidManifest.xml').write_text(f'<manifest xmlns:android="http://schemas.android.com/apk/res/android">{permission}<application android:label="SignalID probe {stage}" android:theme="{theme}"><activity android:name=".MainActivity" android:exported="true"><intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity></application></manifest>')
    base='android.app.Activity' if stage=='A' else 'androidx.appcompat.app.AppCompatActivity'
    body='android.widget.TextView t=new android.widget.TextView(this); t.setText("SignalID security probe A"); setContentView(t);' if stage=='A' else 'setContentView(R.layout.activity_main);'
    if stage in ['C','D']: body+=' new org.jtransforms.fft.DoubleFFT_1D(8).realForward(new double[8]);'
    (java/'MainActivity.java').write_text(f'package com.tortillum.signalid; public class MainActivity extends {base} {{ @Override public void onCreate(android.os.Bundle b) {{ super.onCreate(b); {body} }} }}')
