# -*- coding: utf-8 -*-
from django.db import models
from django.contrib.auth.models import User

class File(models.Model):
    """
    文件模型
    """
    name = models.CharField(max_length=255, verbose_name=u'文件名')
    original_name = models.CharField(max_length=255, verbose_name=u'原始文件名')
    size = models.IntegerField(verbose_name=u'文件大小(字节)')
    content_type = models.CharField(max_length=50, verbose_name=u'文件类型')
    path = models.CharField(max_length=500, verbose_name=u'文件存储路径')
    created_by = models.ForeignKey(User, related_name='created_files', verbose_name=u'创建人')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=u'创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name=u'更新时间')
    is_deleted = models.BooleanField(default=False, verbose_name=u'是否删除')
    deleted_at = models.DateTimeField(null=True, blank=True, verbose_name=u'删除时间')
    deleted_by = models.ForeignKey(User, null=True, blank=True, related_name='deleted_files', verbose_name=u'删除人')
    version = models.IntegerField(default=1, verbose_name=u'当前版本')
    
    def __unicode__(self):
        return self.name
    
    class Meta:
        verbose_name = u'文件'
        verbose_name_plural = u'文件管理'

class FileVersion(models.Model):
    """
    文件版本模型
    """
    file = models.ForeignKey(File, related_name='versions', verbose_name=u'所属文件')
    version = models.IntegerField(verbose_name=u'版本号')
    size = models.IntegerField(verbose_name=u'文件大小(字节)')
    path = models.CharField(max_length=500, verbose_name=u'版本文件存储路径')
    created_by = models.ForeignKey(User, verbose_name=u'创建人')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=u'创建时间')
    comment = models.CharField(max_length=255, null=True, blank=True, verbose_name=u'版本说明')
    
    def __unicode__(self):
        return u'%s - 版本 %d' % (self.file.name, self.version)
    
    class Meta:
        verbose_name = u'文件版本'
        verbose_name_plural = u'文件版本管理'
        unique_together = ('file', 'version')

class FileOperation(models.Model):
    """
    文件操作痕迹模型
    """
    OPERATION_TYPE_CHOICES = (
        ('create', u'创建'),
        ('update', u'更新'),
        ('delete', u'删除'),
        ('restore', u'恢复'),
        ('download', u'下载'),
        ('share', u'分享'),
        ('rename', u'重命名'),
    )
    
    file = models.ForeignKey(File, related_name='operations', verbose_name=u'所属文件')
    operation_type = models.CharField(max_length=20, choices=OPERATION_TYPE_CHOICES, verbose_name=u'操作类型')
    operation_user = models.ForeignKey(User, verbose_name=u'操作人')
    operation_time = models.DateTimeField(auto_now_add=True, verbose_name=u'操作时间')
    operation_ip = models.CharField(max_length=15, verbose_name=u'操作IP')
    description = models.CharField(max_length=255, null=True, blank=True, verbose_name=u'操作描述')
    version_before = models.IntegerField(null=True, blank=True, verbose_name=u'操作前版本')
    version_after = models.IntegerField(null=True, blank=True, verbose_name=u'操作后版本')
    
    def __unicode__(self):
        return u'%s - %s - %s' % (self.file.name, self.get_operation_type_display(), self.operation_user.username)
    
    class Meta:
        verbose_name = u'文件操作痕迹'
        verbose_name_plural = u'文件操作痕迹管理'

class FileShare(models.Model):
    """
    文件分享模型
    """
    file = models.ForeignKey(File, related_name='shares', verbose_name=u'所属文件')
    shared_by = models.ForeignKey(User, related_name='shared_files', verbose_name=u'分享人')
    shared_to = models.ForeignKey(User, related_name='received_files', verbose_name=u'接收人')
    shared_at = models.DateTimeField(auto_now_add=True, verbose_name=u'分享时间')
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name=u'过期时间')
    is_active = models.BooleanField(default=True, verbose_name=u'是否有效')
    
    def __unicode__(self):
        return u'%s - 分享给 %s' % (self.file.name, self.shared_to.username)
    
    class Meta:
        verbose_name = u'文件分享'
        verbose_name_plural = u'文件分享管理'

class FileLock(models.Model):
    """
    文件锁定模型，用于解决并发编辑冲突
    """
    file = models.ForeignKey(File, related_name='locks', verbose_name=u'所属文件')
    locked_by = models.ForeignKey(User, verbose_name=u'锁定人')
    locked_at = models.DateTimeField(auto_now_add=True, verbose_name=u'锁定时间')
    expires_at = models.DateTimeField(verbose_name=u'过期时间')
    is_active = models.BooleanField(default=True, verbose_name=u'是否有效')
    
    def __unicode__(self):
        return u'%s - 被 %s 锁定' % (self.file.name, self.locked_by.username)
    
    class Meta:
        verbose_name = u'文件锁定'
        verbose_name_plural = u'文件锁定管理'
