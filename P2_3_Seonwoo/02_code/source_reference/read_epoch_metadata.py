"""Read only the HDF5 metadata needed to audit retained trial masks."""
import io, json, urllib.request, pathlib, hashlib
import h5py, numpy as np

class RangeReader(io.RawIOBase):
    def __init__(self, url, size):
        self.url, self.size, self.pos = url, int(size), 0
        self.cache = {}; self.block = 65536; self.transferred = 0
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos
    def seek(self, offset, whence=0):
        self.pos = offset if whence == 0 else self.pos + offset if whence == 1 else self.size + offset
        return self.pos
    def read(self, n=-1):
        end = self.size if n < 0 else min(self.pos+n,self.size)
        parts=[]
        while self.pos < end:
            block = self.pos // self.block
            if block not in self.cache:
                start = block*self.block; stop=min(start+self.block,self.size)-1
                req=urllib.request.Request(self.url,headers={'Range':f'bytes={start}-{stop}'})
                with urllib.request.urlopen(req,timeout=45) as r:
                    if r.status != 206: raise ValueError('Server did not honor byte range')
                    b=r.read()
                assert len(b)==stop-start+1
                self.transferred += len(b);self.cache[block]=b
            part=self.cache[block][self.pos%self.block:min(end-block*self.block,self.block)]
            self.pos += len(part);parts.append(part)
        return b''.join(parts)
    def readinto(self,b):
        data=self.read(len(b));b[:len(data)]=data;return len(data)

def extract(job, dest):
    rr=RangeReader(job['url'],job['size'])
    with h5py.File(rr,'r') as h:
        bad=np.asarray(h['badEpoch']).ravel().astype(bool)
        times=np.asarray(h['times']).ravel()
        rate=float(np.asarray(h['srate']).squeeze())
        shape=list(h['data'].shape)
    sid=job['name'].split('_')[0]
    dest=pathlib.Path(dest);dest.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(dest/f'{sid}_epoch_metadata.npz',bad_epoch=bad,times_ms=times,srate_hz=rate,data_shape=shape)
    return {'subject_id':sid,'source_file':job['name'],'source_url':job['source_url'],
        'source_size_bytes':int(job['size']),'bytes_read':rr.transferred,'n_epochs':len(bad),
        'bad_epochs':int(bad.sum()),'data_shape':shape,'srate_hz':rate,
        'metadata_sha256':hashlib.sha256((dest/f'{sid}_epoch_metadata.npz').read_bytes()).hexdigest(),
        'full_source_sha256_rechecked':False,'retrieval':'HDF5 byte-range metadata read; signal data not read'}

if __name__=='__main__':
    import sys,concurrent.futures
    jobs=json.load(open(sys.argv[1]));dest=pathlib.Path(sys.argv[2])
    prior=json.loads((dest/'source_manifest.json').read_text()) if (dest/'source_manifest.json').exists() else []
    done={x['subject_id']:x for x in prior}
    def safe(j):
        sid=j['name'].split('_')[0]
        if sid in done:return done[sid]
        try:return extract(j,dest)
        except Exception as e:return {'subject_id':sid,'error':type(e).__name__,'message':str(e)}
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        out=list(ex.map(safe,jobs))
    good=[x for x in out if 'error' not in x];failed=[x for x in out if 'error' in x]
    for x in good:done[x['subject_id']]=x
    (dest/'source_manifest.json').write_text(json.dumps(list(done.values()),indent=2))
    pathlib.Path(sys.argv[1]+'.failures.json').write_text(json.dumps(failed,indent=2))
    print(json.dumps({'completed':len(done),'failed':len(failed),'failed_ids':[x['subject_id'] for x in failed]},indent=2))
    if failed:sys.exit(1)
