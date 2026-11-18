package uz.ovozxat;

import de.sciss.jump3r.mp3.BitStream;
import de.sciss.jump3r.mp3.GainAnalysis;
import de.sciss.jump3r.mp3.GetAudio;
import de.sciss.jump3r.mp3.ID3Tag;
import de.sciss.jump3r.mp3.Lame;
import de.sciss.jump3r.mp3.LameGlobalFlags;
import de.sciss.jump3r.mp3.MPEGMode;
import de.sciss.jump3r.mp3.Parse;
import de.sciss.jump3r.mp3.Presets;
import de.sciss.jump3r.mp3.Quantize;
import de.sciss.jump3r.mp3.QuantizePVT;
import de.sciss.jump3r.mp3.Reservoir;
import de.sciss.jump3r.mp3.Takehiro;
import de.sciss.jump3r.mp3.VBRTag;
import de.sciss.jump3r.mp3.VbrMode;
import de.sciss.jump3r.mp3.Version;
import de.sciss.jump3r.mpg.Common;
import de.sciss.jump3r.mpg.Interface;
import de.sciss.jump3r.mpg.MPGLib;
import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.OutputStream;

public final class Mp3Enc {
    private final LameGlobalFlags gfp;
    private final Lame lame;
    private final byte[] mp3;
    private final OutputStream out;

    public Mp3Enc(OutputStream outputStream, int i, int i2) {
        Lame lame = new Lame();
        this.lame = lame;
        this.mp3 = new byte[Lame.LAME_MAXMP3BUFFER];
        this.out = outputStream;
        GetAudio getAudio = new GetAudio();
        GainAnalysis gainAnalysis = new GainAnalysis();
        BitStream bitStream = new BitStream();
        Presets presets = new Presets();
        QuantizePVT quantizePVT = new QuantizePVT();
        Quantize quantize = new Quantize();
        VBRTag vBRTag = new VBRTag();
        Version version = new Version();
        ID3Tag iD3Tag = new ID3Tag();
        Reservoir reservoir = new Reservoir();
        Takehiro takehiro = new Takehiro();
        Parse parse = new Parse();
        MPGLib mPGLib = new MPGLib();
        Interface r1 = new Interface();
        Common common = new Common();
        lame.setModules(gainAnalysis, bitStream, presets, quantizePVT, quantize, vBRTag, version, iD3Tag, mPGLib);
        bitStream.setModules(gainAnalysis, mPGLib, version, vBRTag);
        iD3Tag.setModules(bitStream, version);
        presets.setModules(lame);
        quantize.setModules(bitStream, reservoir, quantizePVT, takehiro);
        quantizePVT.setModules(takehiro, reservoir, lame.enc.psy);
        reservoir.setModules(bitStream);
        takehiro.setModules(quantizePVT);
        vBRTag.setModules(lame, bitStream, version);
        getAudio.setModules(parse, mPGLib);
        parse.setModules(version, iD3Tag, presets);
        mPGLib.setModules(r1, common);
        r1.setModules(vBRTag, common);
        LameGlobalFlags lame_init = lame.lame_init();
        this.gfp = lame_init;
        lame_init.num_channels = 1;
        lame_init.in_samplerate = i;
        lame_init.out_samplerate = i;
        lame_init.mode = MPEGMode.MONO;
        lame_init.VBR = VbrMode.vbr_off;
        lame_init.brate = i2;
        lame_init.quality = 5;
        iD3Tag.id3tag_init(lame_init);
        lame_init.write_id3tag_automatic = false;
        lame_init.findReplayGain = false;
        lame.lame_init_params(lame_init);
    }

    public void write(byte[] bArr, int i, int i2) throws IOException {
        int i3 = i2 / 2;
        if (i3 == 0) {
            return;
        }
        int[] iArr = new int[i3];
        for (int i4 = 0; i4 < i3; i4++) {
            int i5 = (i4 * 2) + i;
            iArr[i4] = ((short) ((bArr[i5 + 1] << 8) | (bArr[i5] & 255))) << 16;
        }
        int i6 = 0;
        while (i6 < i3) {
            int min = Math.min(4608, i3 - i6);
            int[] iArr2 = new int[min];
            System.arraycopy(iArr, i6, iArr2, 0, min);
            Lame lame = this.lame;
            LameGlobalFlags lameGlobalFlags = this.gfp;
            byte[] bArr2 = this.mp3;
            int lame_encode_buffer_int = lame.lame_encode_buffer_int(lameGlobalFlags, iArr2, iArr2, min, bArr2, 0, bArr2.length);
            if (lame_encode_buffer_int > 0) {
                this.out.write(this.mp3, 0, lame_encode_buffer_int);
            }
            i6 += min;
        }
    }

    public void close() throws IOException {
        Lame lame = this.lame;
        LameGlobalFlags lameGlobalFlags = this.gfp;
        byte[] bArr = this.mp3;
        int lame_encode_flush = lame.lame_encode_flush(lameGlobalFlags, bArr, 0, bArr.length);
        if (lame_encode_flush > 0) {
            this.out.write(this.mp3, 0, lame_encode_flush);
        }
        this.lame.lame_close(this.gfp);
        this.out.close();
    }

    public static void pcmToMp3(File file, int i, File file2) throws IOException {
        Mp3Enc mp3Enc = new Mp3Enc(new BufferedOutputStream(new FileOutputStream(file2)), i, i >= 32000 ? 64 : 48);
        BufferedInputStream bufferedInputStream = new BufferedInputStream(new FileInputStream(file));
        try {
            byte[] bArr = new byte[16384];
            while (true) {
                int read = bufferedInputStream.read(bArr);
                if (read <= 0) {
                    bufferedInputStream.close();
                    mp3Enc.close();
                    return;
                } else if ((read & 1) == 1) {
                    mp3Enc.write(bArr, 0, read - 1);
                } else {
                    mp3Enc.write(bArr, 0, read);
                }
            }
        } catch (Throwable th) {
            try {
                bufferedInputStream.close();
            } catch (Throwable th2) {
                th.addSuppressed(th2);
            }
            throw th;
        }
    }
}
