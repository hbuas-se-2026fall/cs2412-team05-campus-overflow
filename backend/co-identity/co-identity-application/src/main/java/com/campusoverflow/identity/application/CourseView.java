package com.campusoverflow.identity.application;

import com.campusoverflow.identity.domain.CourseMemberStatus;

/**
 * 课程视图。myRole 仅在成员状态为 APPROVED 时有值（取 CourseRole 名），否则为 null；
 * myStatus 返回 CourseMemberStatus 名（PENDING / APPROVED / REJECTED），非成员为 null，
 * 供前端区分「待审核」与「已拒绝」，避免刷新后重复提交选课申请。
 */
public record CourseView(long id, String code, String name, String term, long teacherId, String teacherName,
                         String myRole, String myStatus) {

    /** 兼容既有 7 参构造点（/auth/me 视图装配与其单测）：有课程角色即视为已批准成员。 */
    public CourseView(long id, String code, String name, String term, long teacherId, String teacherName,
                      String myRole) {
        this(id, code, name, term, teacherId, teacherName, myRole,
                myRole == null ? null : CourseMemberStatus.APPROVED.name());
    }
}
