package uz.ovozxat;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.text.Normalizer;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;

public class Bpe {
    public static final int EOS = 2;
    public static final int UNK = 3;
    private final HashMap<String, Integer> vocab = new HashMap<>(400000);
    private final ArrayList<String> tokens = new ArrayList<>(260000);
    private final HashMap<String, Integer> rank = new HashMap<>(400000);
    private final HashMap<String, int[]> cache = new HashMap<>();

    public Bpe(InputStream inputStream, InputStream inputStream2) throws Exception {
        BufferedReader bufferedReader = new BufferedReader(new InputStreamReader(inputStream, StandardCharsets.UTF_8), 65536);
        int i = 0;
        int i2 = 0;
        while (true) {
            try {
                String readLine = bufferedReader.readLine();
                if (readLine == null) {
                    break;
                }
                this.tokens.add(readLine);
                if (!readLine.isEmpty()) {
                    this.vocab.put(readLine, Integer.valueOf(i2));
                }
                i2++;
            } finally {
            }
        }
        bufferedReader.close();
        bufferedReader = new BufferedReader(new InputStreamReader(inputStream2, StandardCharsets.UTF_8), 65536);
        while (true) {
            try {
                String readLine2 = bufferedReader.readLine();
                if (readLine2 == null) {
                    bufferedReader.close();
                    return;
                } else {
                    if (!readLine2.isEmpty()) {
                        this.rank.put(readLine2, Integer.valueOf(i));
                    }
                    i++;
                }
            } finally {
            }
        }
    }

    public int id(String str) {
        Integer num = this.vocab.get(str);
        if (num == null) {
            return 3;
        }
        return num.intValue();
    }

    private int[] word(String str) {
        int[] iArr = this.cache.get(str);
        if (iArr != null) {
            return iArr;
        }
        ArrayList arrayList = new ArrayList();
        int i = 0;
        while (i < str.length()) {
            int codePointAt = str.codePointAt(i);
            arrayList.add(new String(Character.toChars(codePointAt)));
            i += Character.charCount(codePointAt);
        }
        while (arrayList.size() > 1) {
            int i2 = Integer.MAX_VALUE;
            int i3 = -1;
            int i4 = 0;
            while (i4 < arrayList.size() - 1) {
                int i5 = i4 + 1;
                Integer num = this.rank.get(((String) arrayList.get(i4)) + " " + ((String) arrayList.get(i5)));
                if (num != null && num.intValue() < i2) {
                    i2 = num.intValue();
                    i3 = i4;
                }
                i4 = i5;
            }
            if (i3 < 0) {
                break;
            }
            String str2 = (String) arrayList.get(i3);
            String str3 = (String) arrayList.get(i3 + 1);
            ArrayList arrayList2 = new ArrayList(arrayList.size());
            int i6 = 0;
            while (i6 < arrayList.size()) {
                if (i6 < arrayList.size() - 1 && ((String) arrayList.get(i6)).equals(str2) && ((String) arrayList.get(i6 + 1)).equals(str3)) {
                    arrayList2.add(str2 + str3);
                    i6 += 2;
                } else {
                    arrayList2.add((String) arrayList.get(i6));
                    i6++;
                }
            }
            arrayList = arrayList2;
        }
        int size = arrayList.size();
        int[] iArr2 = new int[size];
        for (int i8 = 0; i8 < size; i8++) {
            iArr2[i8] = id((String) arrayList.get(i8));
        }
        if (this.cache.size() < 20000) {
            this.cache.put(str, iArr2);
        }
        return iArr2;
    }

    public List<Integer> encode(String str) {
        String replace = Normalizer.normalize(str, Normalizer.Form.NFKC).replace((char) 699, '\'').replace((char) 8216, '\'').replace((char) 8217, '\'');
        ArrayList arrayList = new ArrayList();
        for (String str2 : replace.trim().split("\\s+")) {
            if (!str2.isEmpty()) {
                int[] word = word("▁" + str2);
                int length = word.length;
                for (int i = 0; i < length; i++) {
                    arrayList.add(Integer.valueOf(word[i]));
                }
            }
        }
        return arrayList;
    }

    public String decode(List<Integer> list) {
        StringBuilder sb = new StringBuilder();
        Iterator<Integer> it = list.iterator();
        while (it.hasNext()) {
            int intValue = it.next().intValue();
            if (intValue >= 4 && intValue < this.tokens.size()) {
                String str = this.tokens.get(intValue);
                if (str.length() != 8 || str.charAt(3) != '_' || intValue <= 256000) {
                    sb.append(str);
                }
            }
        }
        return sb.toString().replace((char) 9601, ' ').trim();
    }
}
