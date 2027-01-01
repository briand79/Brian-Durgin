#include <string.h>
void *memset(void *dst, int c, size_t n){ unsigned char *d=(unsigned char*)dst; size_t i; for(i=0;i<n;i++) d[i]=(unsigned char)c; return dst; }
void *memcpy(void *dst, const void *src, size_t n){ unsigned char *d=(unsigned char*)dst; const unsigned char *s=(const unsigned char*)src; size_t i; for(i=0;i<n;i++) d[i]=s[i]; return dst; }
void *memmove(void *dst, const void *src, size_t n){ unsigned char *d=(unsigned char*)dst; const unsigned char *s=(const unsigned char*)src; size_t i; if(d<s){ for(i=0;i<n;i++) d[i]=s[i]; } else { for(i=n;i>0;i--) d[i-1]=s[i-1]; } return dst; }
size_t strlen(const char *s){ size_t n=0; while(s[n]!='\0') n++; return n; }
int strcmp(const char *a, const char *b){ size_t i=0; for(;;){ unsigned char ca=(unsigned char)a[i], cb=(unsigned char)b[i]; if(ca!=cb) return (int)ca-(int)cb; if(ca=='\0') return 0; i++; } }
