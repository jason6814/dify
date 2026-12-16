ALTER TABLE attachment
  ADD INDEX IX_Attachment_AttachID (AttachID),
  ALGORITHM = INPLACE, LOCK = NONE;
