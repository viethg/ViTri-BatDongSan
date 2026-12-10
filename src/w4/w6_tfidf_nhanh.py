# TF-IDF nhanh cho điểm Ridge (decision_log điểm 362): tách cụm MỘT lần trên toàn tập văn bản, rồi mỗi lần khớp chỉ chọn cột.
# Tái tạo đúng TfidfVectorizer cấu hình 7e (w6_7e_lib.tfidf): đếm n-gram 1–3 (cùng token_pattern, chữ thường) → min_df, max_df, max_features
# theo đúng sklearn CountVectorizer._limit_features (đếm trên tin khớp) → TfidfTransformer của sklearn (smooth idf, sublinear tf) khớp trên tin khớp.
# Lọc trước: chỉ giữ cụm xuất hiện ở ≥ 20 văn bản của toàn tập (mọi cụm qua min_df 20 trên tin khớp đều còn, nên không đổi từ vựng).
# Thứ tự phần tử trong từng dòng của ma trận tin khớp: sklearn xếp theo lần xuất hiện ĐẦU TIÊN của cụm trong luồng phân tích của tập khớp
# (đánh số từ vựng khi đếm, rồi đổi chỉ số theo chữ cái mà không sắp lại). Bộ giải Ridge nhạy với thứ tự cộng (lệch ~5e-4 nếu chỉ sắp lại chỉ số),
# nên _thu_tu_sklearn tái tạo đúng thứ tự đó từ bảng vị trí đầu P (tính một lần trong dem): với mỗi cụm được giữ, văn bản đầu tiên của tập khớp
# chứa nó và vị trí đầu tiên trong luồng của văn bản đó. Ma trận tin chấm: sklearn sắp chỉ số theo chữ cái (sort_indices).
# Kiểm (điểm 362): điểm Ridge của một fold khớp cách cũ, lệch ≤ 1e-6, trước khi dùng.
import numpy as np, scipy.sparse as sp
from sklearn.feature_extraction.text import CountVectorizer, TfidfTransformer
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import normalize
import w6_7e_lib as E7

P7 = E7.tfidf().get_params()


def dem(txt, vocab=None, min_df=20):
    """Kho đếm cho tập văn bản txt: dict(C = ma trận đếm csr float32, chỉ số sắp theo chữ cái; names; P = csr cùng cấu trúc với C,
    giá trị = 1 + vị trí đầu tiên của cụm trong luồng phân tích của văn bản). vocab=None: lọc trước cụm có ≥ min_df văn bản; có vocab: đếm theo vocab."""
    kw = dict(lowercase=P7["lowercase"], token_pattern=P7["token_pattern"], ngram_range=P7["ngram_range"], dtype=P7["dtype"])
    cvz = CountVectorizer(**kw, min_df=min_df) if vocab is None else CountVectorizer(**kw, vocabulary=list(vocab))
    C = (cvz.fit_transform(txt) if vocab is None else cvz.transform(txt)).tocsr(); C.sort_indices()
    names = cvz.get_feature_names_out(); nl = names.tolist(); an = cvz.build_analyzer()
    pos = np.empty(C.nnz, dtype=np.int32); ip, ix = C.indptr, C.indices
    for r, t in enumerate(txt):
        st = an(t); d = dict(zip(reversed(st), range(len(st), 0, -1)))          # cụm → 1 + vị trí đầu tiên
        pos[ip[r]:ip[r + 1]] = [d[nl[k]] for k in ix[ip[r]:ip[r + 1]]]
    P = C.copy(); P.data = pos
    return dict(C=C, names=names, P=P)


def _thu_tu_sklearn(Xa, Pa):
    """Sắp lại phần tử trong từng dòng của Xa theo thứ tự xuất hiện đầu tiên trong luồng phân tích của tập khớp (như sklearn khi khớp).
    Pa: cùng cấu trúc với Xa, giá trị = 1 + vị trí đầu tiên trong văn bản."""
    assert (Pa.indptr == Xa.indptr).all() and (Pa.indices == Xa.indices).all()
    Pc = Pa.tocsc(); Pc.sort_indices(); assert (np.diff(Pc.indptr) > 0).all()
    dau = Pc.indices[Pc.indptr[:-1]]; vt = Pc.data[Pc.indptr[:-1]]                # văn bản đầu tiên chứa cột, vị trí đầu trong văn bản đó
    rank = np.empty(Xa.shape[1], dtype=np.int64); rank[np.lexsort((vt, dau))] = np.arange(Xa.shape[1])
    inv = np.empty_like(rank); inv[rank] = np.arange(len(rank))
    Z = sp.csr_matrix((Xa.data.copy(), rank[Xa.indices].astype(Xa.indices.dtype), Xa.indptr.copy()), shape=Xa.shape); Z.sort_indices()   # sắp theo thứ hạng (C++)
    Y = sp.csr_matrix((Z.data, inv[Z.indices].astype(Xa.indices.dtype), Z.indptr), shape=Xa.shape); Y.has_sorted_indices = False
    return Y


def tfidf_tu_dem(kho, a_idx, c_idx, norm="l2", Cc=None):
    """Như E7.tfidf().fit_transform(txt[a_idx]) và .transform(txt chấm). Tin chấm: dòng c_idx của kho, hoặc ma trận đếm Cc riêng
    (đếm theo kho["names"], chỉ số đã sắp). Trả (Xa, Xc, chỉ số cột giữ)."""
    C = kho["C"]; Xa = C[a_idx]; n = Xa.shape[0]
    high = P7["max_df"] * n if not isinstance(P7["max_df"], (int, np.integer)) else P7["max_df"]; low = P7["min_df"]; limit = P7["max_features"]
    dfs = np.bincount(Xa.indices, minlength=C.shape[1])
    mask = (dfs <= high) & (dfs >= low)
    if limit is not None and mask.sum() > limit:
        tfs = np.asarray(Xa.sum(axis=0)).ravel()
        mask_inds = (-tfs[mask]).argsort()[:limit]
        new = np.zeros(len(dfs), dtype=bool); new[np.where(mask)[0][mask_inds]] = True; mask = new
    keep = np.where(mask)[0]
    Xa = _thu_tu_sklearn(Xa[:, keep], kho["P"][a_idx][:, keep])
    Xc = (C[c_idx] if Cc is None else Cc)[:, keep]; Xc.sort_indices()            # sklearn: tin chấm có chỉ số sắp theo chữ cái
    tt = TfidfTransformer(norm=norm, use_idf=P7["use_idf"], smooth_idf=P7["smooth_idf"], sublinear_tf=P7["sublinear_tf"]).fit(Xa)
    return tt.transform(Xa), tt.transform(Xc), keep


def kc(kho, y, a_idx, c_idx, giu_cot=None, alpha=3.0, Cc=None):
    """Điểm Ridge: khớp trên a_idx, chấm c_idx (hoặc Cc). giu_cot: bool theo cột của kho (None: như 7e/h8; có: như h8s, bỏ cột rồi mới chuẩn hóa l2)."""
    if giu_cot is None:
        Xa, Xc, _ = tfidf_tu_dem(kho, a_idx, c_idx, Cc=Cc)
    else:
        Xa, Xc, keep = tfidf_tu_dem(kho, a_idx, c_idx, norm=None, Cc=Cc); g = giu_cot[keep]
        Xa, Xc = normalize(Xa[:, g]), normalize(Xc[:, g])
    return Ridge(alpha=alpha).fit(Xa, y[a_idx]).predict(Xc)


def diem_mot(kho, y, groups, tr, te, giu_cot=None, seed=42, Cc=None):
    """Như w6_7e_lib.diem_mot: tin học nhận điểm ngoài 5 fold trong (GroupKFold theo groups); tin te (hoặc ma trận Cc) nhận điểm khớp trên toàn tr."""
    s_tr = np.full(len(tr), np.nan)
    for a_i, c_i in GroupKFold(5, shuffle=True, random_state=seed).split(tr, groups=groups[tr]):
        s_tr[c_i] = kc(kho, y, tr[a_i], tr[c_i], giu_cot)
    assert np.isfinite(s_tr).all()
    return s_tr, kc(kho, y, tr, te, giu_cot, Cc=Cc)
