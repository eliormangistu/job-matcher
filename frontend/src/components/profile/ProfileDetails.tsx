"use client";

import { ChangeEvent, useEffect, useRef, useState } from "react";

import { useAuth } from "@/context/AuthContext";

import { updateUserProfile, deleteUserAvatar } from "@/api/user";

import { handleDialogKeyDown } from "@/utils/accessibility";

import { Trash2 } from "lucide-react";
import { Button, Card, Image, Input } from "@/features/ui";

import "@/styles/features/profile/_profile-details.scss";

interface ProfileDetailsProps {
  isOpen: boolean;
  onClose: () => void;
}

export default function ProfileDetails({
  isOpen,
  onClose,
}: ProfileDetailsProps) {
  const { user, refreshUser } = useAuth();

  const dialogRef = useRef<HTMLElement>(null);
  const closeButtonRef = useRef<HTMLButtonElement>(null);
  const avatarInputRef = useRef<HTMLInputElement>(null);

  const [name, setName] = useState("");
  const [selectedAvatar, setSelectedAvatar] = useState<File | null>(null);
  const [removeAvatar, setRemoveAvatar] = useState(false);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);

  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  // Initialize form when the dialog opens
  useEffect(() => {
    if (!isOpen) {
      return;
    }

    setName(user?.name ?? "");
    setSelectedAvatar(null);
    setRemoveAvatar(false);
    setError("");

    if (avatarInputRef.current) {
      avatarInputRef.current.value = "";
    }
  }, [isOpen, user]);

  // Create and clean up avatar preview
  useEffect(() => {
    if (!selectedAvatar) {
      setPreviewUrl(null);
      return;
    }

    const objectUrl = URL.createObjectURL(selectedAvatar);

    setPreviewUrl(objectUrl);

    return () => {
      URL.revokeObjectURL(objectUrl);
    };
  }, [selectedAvatar]);

  // Manage keyboard navigation and focus
  useEffect(() => {
    if (!isOpen) {
      return;
    }

    const previousActiveElement = document.activeElement as HTMLElement | null;

    closeButtonRef.current?.focus();

    function handleKeyDown(event: KeyboardEvent) {
      const dialog = dialogRef.current;

      if (!dialog) {
        return;
      }

      handleDialogKeyDown(event, dialog, onClose);
    }

    document.addEventListener("keydown", handleKeyDown);

    return () => {
      document.removeEventListener("keydown", handleKeyDown);
      previousActiveElement?.focus();
    };
  }, [isOpen, onClose]);

  if (!isOpen) {
    return null;
  }

  function handleAvatarChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];

    if (!file) {
      return;
    }

    setSelectedAvatar(file);
    setRemoveAvatar(false);
    setError("");
  }

  function handleAvatarRemoval() {
    setSelectedAvatar(null);
    setRemoveAvatar(true);

    if (avatarInputRef.current) {
      avatarInputRef.current.value = "";
    }
  }

  async function handleSave() {
    const updatedName = name.trim();
    const nameChanged = updatedName !== user?.name;
    const avatarChanged = selectedAvatar !== null;

    if (!updatedName) {
      setError("Name cannot be empty.");
      return;
    }

    if (!nameChanged && !avatarChanged && !removeAvatar) {
      onClose();
      return;
    }

    setSaving(true);
    setError("");

    try {
      if (nameChanged || avatarChanged) {
        const formData = new FormData();

        if (nameChanged) {
          formData.append("name", updatedName);
        }

        if (selectedAvatar) {
          formData.append("avatar", selectedAvatar);
        }

        await updateUserProfile(formData);
      }

      if (removeAvatar) {
        await deleteUserAvatar();
      }

      await refreshUser();
      onClose();
    } catch {
      setError("Could not update your profile. Please try again.");
    } finally {
      setSaving(false);
    }
  }

  const currentAvatar = removeAvatar
    ? null
    : previewUrl || user?.avatar_url || null;

  return (
    <div
      className="profile-details-overlay"
      role="presentation"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget && !saving) {
          onClose();
        }
      }}
    >
      <Card
        as="article"
        ref={dialogRef}
        className="profile-details-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="profile-details-title"
        tabIndex={-1}
      >
        <Button
          ref={closeButtonRef}
          type="button"
          className="profile-details-close"
          onClick={onClose}
          disabled={saving}
          aria-label="Close profile editor"
        >
          <span aria-hidden="true">×</span>
        </Button>

        <h2 id="profile-details-title">Edit Profile</h2>

        <div className="profile-details-form">
          <div className="profile-details-avatar">
            <div className="profile-avatar-wrapper">
              <Button
                type="button"
                className="profile-avatar"
                onClick={() => avatarInputRef.current?.click()}
                disabled={saving}
                aria-label="Choose profile picture"
              >
                {currentAvatar ? (
                  <Image
                    src={currentAvatar}
                    alt=""
                    width={128}
                    height={128}
                    className="ui-image--avatar"
                  />
                ) : (
                  <span className="profile-avatar-placeholder">
                    {name.charAt(0).toUpperCase() || "?"}
                  </span>
                )}
              </Button>

              {(user?.avatar_url || selectedAvatar) && !removeAvatar && (
                <Button
                  type="button"
                  className="profile-avatar-remove-button"
                  onClick={handleAvatarRemoval}
                  disabled={saving}
                  aria-label="Remove profile picture"
                >
                  <Trash2 size={16} strokeWidth={2} />
                </Button>
              )}
            </div>

            <input
              ref={avatarInputRef}
              type="file"
              accept="image/*"
              className="profile-avatar-input"
              onChange={handleAvatarChange}
            />

            <p>Click the image to upload a new picture</p>
          </div>

          <label className="profile-details-label" htmlFor="profile-name">
            Name
            <Input
              id="profile-name"
              variant="profile"
              type="text"
              value={name}
              onChange={(event) => {
                setName(event.target.value);
                setError("");
              }}
              maxLength={100}
              disabled={saving}
              required
            />
          </label>

          {error && (
            <p className="profile-details-error" role="alert">
              {error}
            </p>
          )}
        </div>

        <div className="profile-details-actions">
          <Button
            type="button"
            className="profile-details-cancel"
            onClick={onClose}
            disabled={saving}
          >
            Cancel
          </Button>

          <Button
            type="button"
            className="profile-details-save"
            onClick={handleSave}
            disabled={saving}
          >
            {saving ? "Saving..." : "Save Changes"}
          </Button>
        </div>
      </Card>
    </div>
  );
}
