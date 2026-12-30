SELECT agg.IPAddr,
       agg.SubscriberID,
       agg.LoginCount,
       agg.FirstLoginTS,
       agg.LastLoginTS,
       s.ID            AS SubscriberRowID,
       s.Name,
       s.OrgNameEng,
       s.OrgNameChi,
       s.Type,
       s.Status,
       s.Address,
       s.PriContactName, s.PriContactPost, s.PriContactTel, s.PriContactMobile, s.PriContactEmail,
       s.ITContactName,  s.ITContactPost,  s.ITContactTel,  s.ITContactMobile,  s.ITContactEmail
FROM (
    SELECT IPAddr, SubscriberID,
           COUNT(*)      AS LoginCount,
           MIN(ActionTS) AS FirstLoginTS,
           MAX(ActionTS) AS LastLoginTS
    FROM LoginLogoutLogSub
    WHERE IPAddr IN ('118.142.72.54','124.156.115.26','203.168.132.107','43.132.191.253')
      AND Action = 'I'          -- 只看登录；想看登出删掉这行
    GROUP BY IPAddr, SubscriberID
) agg
LEFT JOIN Subscriber s ON s.SubscriberID = agg.SubscriberID
ORDER BY agg.IPAddr, agg.LoginCount DESC;
